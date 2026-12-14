# Technical decisions and risks

| Risk or observation | Response | Verification |
|---|---|---|
| The same seed reproduced every level | Generate at each start, using the configured seed only on level one | Compare two runs |
| A top-level copy could mask the evaluator's package | Load the installed package first and keep an unchanged fallback under pacman/vendor | Check the imported module and package hashes |
| A malformed score file could interrupt startup | Handle decoding, numeric conversion, nesting and file errors | Load damaged files in a temporary directory |
| A lethal collision on the final dot could be followed by advancement | Stop the update after a terminal collision or completed level | Check outcome precedence |
| Linux bundle failed on an optional pkg_resources dependency | Exclude that module and use Pygame's filesystem resource fallback | Launch a freshly unpacked ZIP |
| Platform compatibility varies with CPU and system libraries | Build on Linux for the target CPU | Test the download on the review machine |

## Rendering review

The renderer operates on image buffers. The intended MiniLibX comparisons
are window creation (mlx_new_window), image allocation and pixel access
(mlx_new_image and mlx_get_data_addr), image presentation
(mlx_put_image_to_window), text (mlx_string_put) and events (mlx_hook).
See the [Linux MLX header](https://github.com/42Paris/minilibx-linux/blob/master/mlx.h).

raster.py computes sampling, orientation, circles, borders and walls in
Python. Pygame still provides PNG decoding, font rendering, alpha copying,
surfaces, timing and input. The comparison is functional. Direct equivalence
for the chosen MLX variant, especially PNG and fonts, needs evaluator review.
The retained ghost spawns are one cell from the literal corners.
