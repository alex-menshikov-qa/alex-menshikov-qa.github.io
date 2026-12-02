# alex-menshikov-qa.github.io

My QA portfolio site: **https://alex-menshikov-qa.github.io/**

It shows how I work: a [test stand](https://github.com/alex-menshikov-qa/space-shuttle-qa-stand) I designed, the automated tests I wrote for it, the manual test documentation behind it, and my game testing work.

## Layout

- `site/`: the site itself, static HTML. Only this folder is published.
- `gen/`: scripts that build some of the pages, see [gen/README.md](gen/README.md).
- `.github/workflows/pages.yml`: on every pull request, checks that each local link and `#anchor` resolves; on `main`, also packs `site/` and publishes it to GitHub Pages.

The pages, the page generators in `gen/` and the CI workflow were built with Claude (Anthropic); the content, the test documentation and the bug reports are mine.
