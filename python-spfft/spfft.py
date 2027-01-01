"""NumPy interface to SpFFT, a 3D FFT between a sparse set of frequencies and a dense grid.

>>> import numpy as np, spfft
>>> plan = spfft.Plan((16, 16, 16), [(0, 0, 0), (0, 0, 1), (-1, 2, 0)])
>>> grid = plan.backward(np.array([1, 2j, 3]))
>>> np.allclose(plan.forward(grid, scale=True), [1, 2j, 3])
True

Axes follow NumPy order: indices[i, k] is the frequency on axis k of the grid. The module calls the C interface
of SpFFT 1.x on the host and covers transforms local to one process.
"""

import ctypes
import operator
import threading
import weakref

import numpy as np

__version__ = "0.1.0"
__all__ = ["Plan", "SpfftError"]

_PU_HOST = 1
_INDEX_TRIPLETS = 0
_TRANS_C2C, _TRANS_R2C = 0, 1
_NO_SCALING, _FULL_SCALING = 0, 1
_INT_MAX = 2**31 - 1

# enum SpfftError of spfft/errors.h, in order.
_ERRORS = (
    "success",
    "unknown error",
    "invalid handle",
    "integer overflow",
    "host allocation failed",
    "invalid parameter",
    "duplicate indices",
    "invalid indices",
    "library built without MPI support",
    "MPI error",
    "parameters differ between MPI ranks",
    "host execution failed",
    "FFTW error",
)

_lib = ctypes.CDLL("libspfft.so.1")


class SpfftError(RuntimeError):
    """An SpFFT call returned an error; `code` holds its SpfftError value."""

    def __init__(self, code):
        self.code = code
        super().__init__(_ERRORS[code] if 0 <= code < len(_ERRORS) else f"error code {code}")


def _check(code, _function, _arguments):
    if code != 0:
        raise SpfftError(code)


def _declare(prefix):
    pointer, integer = ctypes.c_void_p, ctypes.c_int
    signatures = {
        "create_independent": [ctypes.POINTER(pointer)] + [integer] * 8 + [pointer],
        "destroy": [pointer],
        "backward_ptr": [pointer, pointer, pointer],
        "forward_ptr": [pointer, pointer, pointer, integer],
    }
    functions = {}
    for name, argtypes in signatures.items():
        function = getattr(_lib, prefix + name)
        function.argtypes = argtypes
        function.restype = integer
        function.errcheck = _check
        functions[name] = function
    return functions


# Complex dtype -> (dtype of a real grid, C functions of that precision).
_PRECISIONS = {
    np.dtype(np.complex128): (np.dtype(np.float64), _declare("spfft_transform_")),
    np.dtype(np.complex64): (np.dtype(np.float32), _declare("spfft_float_transform_")),
}


class Plan:
    """A transform between the frequencies `indices` and a dense grid of `shape`.

    shape    grid shape (n0, n1, n2).
    indices  integer array (count, 3) of distinct frequencies. All lie in [0, n), or all are centered, from
             -((n - 1) // 2) to n // 2.
    real     the grid is real. As in numpy.fft.rfftn, the last axis then holds frequencies 0 to n2 // 2. The planes
             at 0 and, for even n2, at n2 // 2 hold conjugate pairs; backward needs both members of each pair,
             because SpFFT 1.x restores only some of the missing ones.
    dtype    complex128 or complex64, the dtype of the frequency values.
    threads  OpenMP threads; None takes the OpenMP default. Where other jobs hold the cores, set fewer threads or
             OMP_WAIT_POLICY=passive, since idle libgomp threads spin.

    A plan runs one transform at a time; calls from several threads wait for each other.
    """

    def __init__(self, shape, indices, *, real=False, dtype=np.complex128, threads=None):
        shape = tuple(operator.index(n) for n in shape)
        if len(shape) != 3 or min(shape) < 1:
            raise ValueError(f"shape must be three positive lengths, got {shape}")
        # SpFFT 1.x multiplies the three lengths as C int before it allocates the grid.
        if shape[0] * shape[1] * shape[2] > _INT_MAX:
            raise ValueError(f"a grid of shape {shape} exceeds {_INT_MAX} points")
        dtype = np.dtype(dtype)
        if dtype not in _PRECISIONS:
            raise TypeError(f"dtype must be complex128 or complex64, got {dtype}")
        threads = -1 if threads is None else operator.index(threads)
        if threads == 0 or threads < -1 or threads > _INT_MAX:
            raise ValueError("threads must be a positive integer or None")

        indices = np.asarray(indices)
        if indices.size == 0:
            indices = np.empty((0, 3), dtype=np.int64)
        if indices.ndim != 2 or indices.shape[1] != 3:
            raise ValueError(f"indices must have shape (count, 3), got {indices.shape}")
        if indices.dtype.kind not in "iu":
            raise TypeError(f"indices must be integers, got {indices.dtype}")
        lengths = np.array(shape)
        if np.any(indices < -((lengths - 1) // 2)) or np.any(indices >= lengths):
            raise ValueError("indices lie outside the grid")
        wrapped = indices.astype(np.int64) % lengths
        places = np.ravel_multi_index(tuple(wrapped.T), shape)
        if np.unique(places).size != places.size:
            raise ValueError("indices repeat a frequency")
        # A frequency and its conjugate both lie in the half spectrum where the last axis is its own negative.
        paired = wrapped[wrapped[:, 2] == -wrapped[:, 2] % shape[2]]
        partners = np.ravel_multi_index(tuple((-paired % lengths).T), shape)
        self._pairs_complete = bool(np.isin(partners, places).all())

        self.shape = shape
        self.size = len(indices)
        self.real = bool(real)
        self.dtype = dtype
        real_dtype, self._functions = _PRECISIONS[dtype]
        self.grid_dtype = real_dtype if self.real else dtype
        self._lock = threading.Lock()

        # SpFFT orders each triplet (x, y, z), with x the contiguous axis of the grid.
        triplets = np.ascontiguousarray(indices[:, ::-1], dtype=np.intc)
        handle = ctypes.c_void_p()
        self._functions["create_independent"](
            ctypes.byref(handle),
            threads,
            _PU_HOST,
            _TRANS_R2C if self.real else _TRANS_C2C,
            shape[2],
            shape[1],
            shape[0],
            self.size,
            _INDEX_TRIPLETS,
            triplets.ctypes.data,
        )
        self._handle = handle
        weakref.finalize(self, self._functions["destroy"], handle)

    def backward(self, values, out=None):
        """Sum values[i] * exp(+2j pi sum_k indices[i, k] r_k / n_k) at every grid point r, unscaled."""
        if self.real and not self._pairs_complete:
            raise ValueError("a real backward transform needs both frequencies of each conjugate pair")
        values = _as_input(values, (self.size,), self.dtype, "values")
        out = _as_output(out, self.shape, self.grid_dtype, values)
        with self._lock:
            self._functions["backward_ptr"](self._handle, values.ctypes.data, out.ctypes.data)
        return out

    def forward(self, grid, out=None, *, scale=False):
        """Sum the grid with exponent sign -1 at every frequency; `scale` divides by the number of grid points."""
        grid = _as_input(grid, self.shape, self.grid_dtype, "grid")
        out = _as_output(out, (self.size,), self.dtype, grid)
        scaling = _FULL_SCALING if scale else _NO_SCALING
        with self._lock:
            self._functions["forward_ptr"](self._handle, grid.ctypes.data, out.ctypes.data, scaling)
        return out


def _as_input(array, shape, dtype, name):
    array = np.asarray(array)
    if array.shape != shape:
        raise ValueError(f"{name} must have shape {shape}, got {array.shape}")
    if not np.can_cast(array.dtype, dtype, "same_kind"):
        raise TypeError(f"{name} of dtype {array.dtype} cannot be cast to {dtype}")
    return np.require(array, dtype, ["C", "A"])


def _as_output(out, shape, dtype, source):
    if out is None:
        return np.empty(shape, dtype)
    if not isinstance(out, np.ndarray) or out.shape != shape or out.dtype != dtype:
        raise ValueError(f"out must be an array of shape {shape} and dtype {dtype}")
    if not (out.flags.c_contiguous and out.flags.aligned and out.flags.writeable):
        raise ValueError("out must be C-contiguous, aligned and writable")
    if np.may_share_memory(out, source):
        raise ValueError("out must not overlap the input")
    return out
