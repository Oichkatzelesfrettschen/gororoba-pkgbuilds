# Review record: gororoba-python-stack under xarray 2026.12.0

Pull request 55. agy read `8e40e87`, andorra and vibe read `4bb947e`, opencode read `4bb947e`; the last fix is `e27fc87`.

## Findings and dispositions

| Reader, severity | Finding | Disposition |
|---|---|---|
| agy, high | Four pins of `requirements.in` stayed at the old releases | Fixed in `4bb947e` |
| agy, high | quantify-core 0.9.1 assigns what `Dataset.update` returns, which is `None` from xarray 2026 on | Fixed in `4bb947e` with a patch and a test |
| agy, medium | The imports of open-webui and openquantum-mcp do not reach `mcp` | Fixed: tests import the client of open-webui (`4bb947e`) and the tools of openquantum-mcp (`e27fc87`) |
| agy, low | xarray 2026 warns on the defaults of `merge` and `concat` | Boundary: the warning announces new defaults in a later xarray; these callers run without warnings as errors |
| opencode, high | openquantum-mcp 0.5.1 does not start under mcp 2, also before this change; vibe saw the same | Fixed in `e27fc87` with a patch and a test |
| opencode, low | `oci.addons.adk.mcp` imports a name that mcp 2 removed | Boundary: an optional extra that the recipe does not install, broken before this change |
| opencode, andorra, low | No test runs the pinned mypy, ruff and pytest-xdist | Boundary: gororoba-quantum runs them at these pins on every change |
| andorra, low | The quantify test passes under the old xarray too | Confirmed: the patch is right under both |
| andorra, vibe, low | quantify-core warns at import that its life has ended | Boundary: known upstream; the plugins that must load without a warning do not import it |
| vibe, low | Other MCP modules of open-webui and the two-dimensional branch of quantify-core have no test | Boundary: vibe imported and opencode ran them, both without a fault |

## Build

`makepkg` from the lock on the compute host, with the whole check: 43 tests pass.
