"""Compare spfft.Plan with numpy.fft on dense grids that hold the same frequencies."""

import gc
import unittest
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import spfft

SHAPES = ((1, 1, 1), (4, 6, 8), (5, 7, 9), (12, 1, 10), (11, 12, 13), (16, 16, 16))
TOLERANCE = {np.complex128: 1e-12, np.complex64: 1e-5}


def sphere(shape, real=False):
    """Centered frequencies inside the ellipsoid of 0.8 times the Nyquist radii, in shuffled order."""
    axes = [np.arange(-((n - 1) // 2), n // 2 + 1) for n in shape]
    if real:
        axes[2] = np.arange(shape[2] // 2 + 1)
    points = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3)
    radii = np.maximum(np.array(shape) / 2 * 0.8, 0.5)
    points = points[np.sum((points / radii) ** 2, axis=1) <= 1]
    return np.random.default_rng(1).permutation(points)


def noise(shape, seed=2):
    rng = np.random.default_rng(seed)
    return rng.normal(size=shape) + 1j * rng.normal(size=shape)


class PlanTest(unittest.TestCase):
    def close(self, got, want, dtype):
        self.assertLessEqual(np.max(np.abs(got - want), initial=0), TOLERANCE[dtype] * (np.max(np.abs(want)) + 1))

    def test_complex_matches_numpy(self):
        for shape in SHAPES:
            for dtype in TOLERANCE:
                with self.subTest(shape=shape, dtype=dtype):
                    indices = sphere(shape)
                    values = noise(len(indices))
                    dense = np.zeros(shape, complex)
                    dense[tuple(indices.T)] = values
                    plan = spfft.Plan(shape, indices, dtype=dtype)
                    grid = plan.backward(values)
                    self.assertEqual((grid.shape, grid.dtype), (shape, dtype))
                    self.close(grid, np.fft.ifftn(dense, norm="forward"), dtype)
                    full = noise(shape, 3)
                    want = np.fft.fftn(full)[tuple(indices.T)]
                    self.close(plan.forward(full), want, dtype)
                    self.close(plan.forward(full, scale=True), want / full.size, dtype)
                    self.close(plan.forward(grid, scale=True), values, dtype)

    def test_real_matches_numpy(self):
        for shape in SHAPES:
            for dtype in TOLERANCE:
                with self.subTest(shape=shape, dtype=dtype):
                    indices = sphere(shape, real=True)
                    full = np.random.default_rng(4).normal(size=shape)
                    spectrum = np.fft.rfftn(full)
                    kept = np.zeros_like(spectrum)
                    kept[tuple(indices.T)] = spectrum[tuple(indices.T)]
                    plan = spfft.Plan(shape, indices, real=True, dtype=dtype)
                    self.close(plan.forward(full), spectrum[tuple(indices.T)], dtype)
                    grid = plan.backward(kept[tuple(indices.T)])
                    self.assertEqual(grid.dtype, plan.grid_dtype)
                    self.close(grid, np.fft.irfftn(kept, s=shape, axes=(0, 1, 2), norm="forward"), dtype)

    def test_every_frequency(self):
        for shape in SHAPES:
            with self.subTest(shape=shape):
                indices = np.indices(shape).reshape(3, -1).T
                values = noise(len(indices))
                want = np.fft.ifftn(values.reshape(shape), norm="forward")
                self.close(spfft.Plan(shape, indices).backward(values), want, np.complex128)
                full = np.random.default_rng(5).normal(size=shape)
                spectrum = np.fft.rfftn(full)
                half = np.indices(spectrum.shape).reshape(3, -1).T
                grid = spfft.Plan(shape, half, real=True).backward(spectrum.ravel())
                self.close(grid, full * full.size, np.complex128)

    def test_lone_member_of_a_conjugate_pair(self):
        shape = (4, 6, 8)
        full = np.random.default_rng(6).normal(size=shape)
        for index in ((1, 0, 0), (0, 2, 0), (1, 3, 4)):
            plan = spfft.Plan(shape, [index], real=True)
            self.close(plan.forward(full), np.fft.rfftn(full)[index], np.complex128)
            with self.assertRaises(ValueError):
                plan.backward([1])
        for index in ((1, 2, 3), (2, 3, 4), (0, 0, 0)):
            kept = np.zeros((4, 6, 5), complex)
            kept[index] = 1
            want = np.fft.irfftn(kept, s=shape, axes=(0, 1, 2), norm="forward")
            self.close(spfft.Plan(shape, [index], real=True).backward([1]), want, np.complex128)

    def test_one_frequency_is_a_plane_wave(self):
        # Distinct lengths and a frequency on one axis at a time expose a transposed axis or a flipped sign.
        shape = (4, 6, 10)
        for axis in range(3):
            index = [0, 0, 0]
            index[axis] = 1
            grid = spfft.Plan(shape, [index]).backward([1])
            want = np.exp(2j * np.pi * np.indices(shape)[axis] / shape[axis])
            self.close(grid, want, np.complex128)

    def test_out_and_strided_input(self):
        shape = (4, 6, 8)
        indices = sphere(shape)
        plan = spfft.Plan(shape, indices)
        out = np.empty(shape, complex)
        values = noise(2 * len(indices))
        self.assertIs(plan.backward(values[::2], out), out)
        self.close(out, plan.backward(values[::2].copy()), np.complex128)
        self.close(plan.forward(np.asfortranarray(out), scale=True), values[::2], np.complex128)

    def test_no_frequencies(self):
        plan = spfft.Plan((4, 4, 4), [])
        self.assertFalse(plan.backward(np.empty(0)).any())
        self.assertEqual(plan.forward(np.ones((4, 4, 4))).shape, (0,))

    def test_threads_share_a_plan(self):
        shape = (16, 16, 16)
        indices = sphere(shape)
        plan = spfft.Plan(shape, indices, threads=2)
        inputs = [noise(len(indices), seed) for seed in range(16)]
        want = [plan.backward(values) for values in inputs]
        with ThreadPoolExecutor(4) as pool:
            for got, exact in zip(pool.map(plan.backward, inputs), want, strict=True):
                self.close(got, exact, np.complex128)

    def test_plans_are_released(self):
        for _ in range(200):
            spfft.Plan((8, 8, 8), [(0, 0, 0)]).backward([1])
        gc.collect()

    def test_refusals(self):
        one = [(0, 0, 0)]
        plan = spfft.Plan((4, 4, 4), one)
        grid = np.zeros((4, 4, 4), complex)
        frozen = grid.copy()
        frozen.flags.writeable = False
        for error, call in (
            (ValueError, lambda: spfft.Plan((4, 4), one)),
            (ValueError, lambda: spfft.Plan((0, 4, 4), one)),
            (ValueError, lambda: spfft.Plan((2048, 2048, 512), one)),
            (ValueError, lambda: spfft.Plan((4, 4, 4), [(4, 0, 0)])),
            (ValueError, lambda: spfft.Plan((4, 4, 4), [(-1, 0, 0), (3, 0, 0)])),
            (ValueError, lambda: spfft.Plan((4, 4, 4), [(-2, 0, 0)])),
            (spfft.SpfftError, lambda: spfft.Plan((4, 4, 4), [(-1, 0, 0), (0, 3, 0)])),
            (ValueError, lambda: spfft.Plan((4, 4, 4), [0, 0, 0])),
            (ValueError, lambda: spfft.Plan((4, 4, 4), one, threads=0)),
            (TypeError, lambda: spfft.Plan((4, 4, 4), [(0.5, 0, 0)])),
            (TypeError, lambda: spfft.Plan((4, 4, 4), one, dtype=float)),
            (spfft.SpfftError, lambda: spfft.Plan((4, 4, 4), [(0, 0, 3)], real=True)),
            (ValueError, lambda: plan.backward([1, 2])),
            (ValueError, lambda: plan.forward(np.zeros((4, 4, 5)))),
            (ValueError, lambda: plan.backward([1], np.zeros((4, 4, 4)))),
            (ValueError, lambda: plan.backward([1], frozen)),
            (ValueError, lambda: plan.forward(grid, grid.reshape(-1)[:1])),
            (TypeError, lambda: spfft.Plan((4, 4, 4), one, real=True).forward(grid)),
        ):
            with self.assertRaises(error):
                call()


if __name__ == "__main__":
    unittest.main()
