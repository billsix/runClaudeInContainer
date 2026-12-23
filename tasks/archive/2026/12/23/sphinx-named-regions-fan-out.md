# Named Sphinx regions: which projects need converting

**Done 2026-12-23.** Every mounted repository was searched for `literalinclude` and for
LaTeX's line-range equivalents. One project selected code by position; it has its task.

| Project | Includes | Finding |
| -- | -- | -- |
| github.com/billsix/spimulator (`pgu/docs`) | 93 | 68 by position: converted in its task `sphinx-named-regions` |
| github.com/billsix/Programming3DComputerGraphics | 185 | named already; the source of the pattern; keeps its own checker |
| github.com/billsix/imps | 43 | named already; the files are upstream code fetched at build time |
| github.com/billsix/programmingFromTheGroundUp | 28 | whole files only |
| github.com/billsix/geometricalgebra | 0 | its generator writes the regions the graphics book shows; keeps its own checker |

No other repository of the maintainer's includes code in a Sphinx page. In imps one name
begins another (`vk_apply`, `vk_apply_renderpass` in the gzdoom book), which works today
only because the shorter one comes first in the file; it was left alone, since the
markers are in a patch to upstream code.
