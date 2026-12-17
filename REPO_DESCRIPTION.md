# Repo settings

## About

Light green pixel-style profile: Flutter & Dart developer from Hannover.

## Topics

profile-readme, github-profile, readme, pixel-art, flutter, dart

## Setup

The repo `rodtskjeg/rodtskjeg` already exists and is public, which is what makes `README.md` show on the profile.

```sh
gh repo edit rodtskjeg/rodtskjeg \
  --description "Light green pixel-style profile: Flutter & Dart developer from Hannover." \
  --add-topic profile-readme --add-topic github-profile --add-topic readme \
  --add-topic pixel-art \
  --add-topic flutter --add-topic dart
```

Then open a PR from the feature branch into `main` and merge it. Check https://github.com/rodtskjeg afterwards.

Notes:
- `header.svg` is referenced by a relative path. It renders on the profile page because the profile README lives in the same repo.
- No third-party images: everything is a local SVG, so the profile always renders the same.

## Automatic updates

The workflow `.github/workflows/update-profile.yml` runs every day at 05:17 UTC (and on manual start, and when `scripts/`, `tests/` or `data/profile.json` change on `main`):

1. `scripts/fetch_stats.py` reads your public repos into `data/stats.json` (the profile repo itself is left out on purpose).
2. The tests in `tests/` run.
3. `scripts/build_svgs.py` rebuilds the SVGs and the project block in `README.md` (between the `PROJECTS:START` / `PROJECTS:END` markers). Do not delete those markers.
4. If anything changed, the bot commits `Update profile stats` to `main`.

What updates itself: project count, language count and bar, and the 4 newest public repos as project cards.
What you edit by hand: `data/profile.json` (name, headline, meta line, extra stat tiles, stack chips, contact cards, description overrides) and the colours in `scripts/build_svgs.py`.

Run it locally with `python3 scripts/fetch_stats.py && python3 scripts/build_svgs.py`. Run the tests with `python3 -m unittest discover -s tests`.
