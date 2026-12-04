# Repo settings

## About

Green-phosphor terminal profile: Flutter & Dart developer from Hannover. Quests, inventory and stats, retro style.

## Topics

profile-readme, github-profile, readme, retro, pixel-art, terminal, flutter, dart

## Setup

The repo `rodtskjeg/rodtskjeg` already exists and is public, which is what makes `README.md` show on the profile.

```sh
gh repo edit rodtskjeg/rodtskjeg \
  --description "Green-phosphor terminal profile: Flutter & Dart developer from Hannover. Quests, inventory and stats, retro style." \
  --add-topic profile-readme --add-topic github-profile --add-topic readme \
  --add-topic retro --add-topic pixel-art --add-topic terminal \
  --add-topic flutter --add-topic dart
```

Then open a PR from the feature branch into `main` and merge it. Check https://github.com/rodtskjeg afterwards.

Notes:
- `header.svg` is referenced by a relative path. It renders on the profile page because the profile README lives in the same repo.
- The typing animation and stats cards are third-party services (readme-typing-svg, github-readme-stats). They can load slowly or fail.
- Section bars, divider, badges, quest cards and the closing line are local pixel-art SVGs in `assets/`, drawn from a 5x7 bitmap font, so they always render. Only the typing animation and stats cards are external.
