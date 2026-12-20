# Page generators

The home page, the five case pages (`mind-map`, `field-validation`, `check-list-web`, `check-list-api`, `test-cases-mobile`) and `404.html` are edited by hand. The other pages are built by these scripts. Run them from the repository root, then always finish with `meta.py` and `check_links.py`.

Python 3.10+ and two packages: `pip install markdown openpyxl` (`markdown` for `build_reports.py`, `openpyxl` for `build_poker.py` and `extract_guides.py`). `extract_guides.py` also needs Pillow (`pip install pillow`) to pull the screenshots out of the xlsx files; building the guides from the ready `gen/guides.json` does not.

The commands below are for Bash (Linux, macOS, Git Bash). In PowerShell use `python` instead of `python3`, and list the pages for `meta.py` explicitly, since PowerShell does not expand `site/*.html` for Python: `python gen/meta.py (Get-ChildItem site -Filter *.html -File).FullName`.

| Page | Command | Source |
|---|---|---|
| `bug-reports.html` | `python3 gen/build_reports.py <stand repo> site` | `docs/bug-reports/*.md` and `docs/defects.md` of a [space-shuttle-qa-stand](https://github.com/alex-menshikov-qa/space-shuttle-qa-stand) clone; copies the screenshots to `site/img/` |
| `poker-bugs.html` | `python3 gen/build_poker.py <bugs.xlsx> site` | my poker bug tracker export, kept privately; media in `site/img/poker/`, `site/video/poker/` |
| `player-bugs.html` | `python3 gen/build_player_bugs.py site` | the reports are in the script; videos in `site/video/player/` |
| `genre-guide.html`, `lqa-checklists.html` | `python3 gen/build_guides.py site` | `gen/guides.json`, made once by `extract_guides.py` from the original xlsx files (kept privately) |
| `vault.html` | `python3 gen/build_vault.py site` | the game list is in the script; screenshots in `site/img/vault/<slug>.jpg` |

Pages built from another page's styles: `bug-reports` takes them from `check-list-web`; `poker-bugs`, `player-bugs` and the guides from `bug-reports`; `vault` from `index`. Rebuild in that order if the shared styles change.

Helpers:

- `topbar.py`: the thin bar that appears at the top of an inner page once its title scrolls away. The generators add it themselves; for a hand-edited page: `python3 gen/topbar.py site/<page>.html`.
- `meta.py`: description, link preview, favicon, canonical address and the easter eggs script (`site/egg.js`) in every page's `<head>`. Run last: `python3 gen/meta.py site/*.html`.
- `check_links.py`: every local link, `#anchor` and screenshot strip (`data-bg`) resolves: `python3 gen/check_links.py site`. CI runs it on every pull request.
