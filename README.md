# CSE362 Course Site

Source of the CSE362 Winter 2027 course site, built with Quarto.

## Preview locally

```
quarto preview
```

## Publish

Before the first push, move `setup/publish.yml` to `.github/workflows/publish.yml`.

Every push to `main` builds the site and publishes it to the `gh-pages` branch through GitHub Actions.
In the repository settings, under Pages, set the source to the `gh-pages` branch.

## Layout

- `index.qmd`, `schedule.qmd`, `company.qmd`, `ethics.qmd`: site pages
- `slides/`: one Quarto reveal.js deck per session
- `labs/`: lab instructions
- `rmc.scss`: slide theme; `site.scss`: site colours
