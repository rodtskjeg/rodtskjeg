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
- Every other image is a local SVG in `assets/` built by `scripts/build_svgs.py` (5x7 bitmap font, identicons, stack/languages/contact cards, green-tinted pixel avatar from `assets/avatar-32.bmp`). Change `PALETTE` / `TINTS` there and run `python3 scripts/build_svgs.py` to re-tint the whole profile. The language counts in `LANGUAGES` are set by hand from the public repos.
