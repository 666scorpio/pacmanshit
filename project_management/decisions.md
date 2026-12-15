# Technical decisions and risks

| Risk or observation | Response | Verification |
|---|---|---|
| The same seed reproduced every level | Generate at each start, using the configured seed only on level one | Compare two runs |
| A top-level copy could mask the evaluator's package | Install the assigned wheel via uv and import mazegenerator directly | Check the imported module and package hashes |
| A malformed score file could interrupt startup | Handle decoding, numeric conversion, nesting and file errors | Load damaged files in a temporary directory |
| A lethal collision on the final dot could be followed by advancement | Stop the update after a terminal collision or completed level | Check outcome precedence |
| Linux bundle failed on an optional pkg_resources dependency | Exclude that module and use Pygame's filesystem resource fallback | Launch a freshly unpacked ZIP |
| Platform compatibility varies with CPU and system libraries | Build on Linux for the target CPU | Test the download on the review machine |

## Rendering review

Following the team's clarification with staff, the UI uses Pygame drawing,
fonts and image transforms. The displayer caches the wall surface and
directional sprites. The monitor handles inputs and frame timing.

## Release dependencies

The assigned 2.1.0 wheel is stored under `pacman/res/`. Removing it
breaks locked installation even when a previous environment still runs.
Check a fresh checkout before submission. The Linux release uses PyInstaller
and keeps the configuration editable alongside the executable.
