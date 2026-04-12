# gh-space-shooter 🚀

Transform your GitHub contribution graph into a retro space shooter animation!

![GitHub Space Shooter](gh-space-shooter.webp)

> This is a modified fork of [czl9707/gh-space-shooter](https://github.com/czl9707/gh-space-shooter) by Lucas Taveira.
> Visual changes include a redesigned ship, retro alien sprites, contribution grid background and day labels.

## GitHub Action Setup

Add this workflow to your profile repository at `.github/workflows/space-shooter.yml`:

```yaml
name: Update Space Shooter

on:
  schedule:
    - cron: '0 0 * * *'  # daily at midnight UTC
  workflow_dispatch:

permissions:
  contents: write

jobs:
  generate:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v6
        with:
          fetch-depth: 2

      - uses: actions/setup-python@v5

      - name: Install package
        run: pip install "git+https://github.com/LucasLimaT/readme-retro-space.git#subdirectory=gh-space-shooter"

      - name: Generate WebP
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: gh-space-shooter YOUR_USERNAME --output gh-space-shooter.webp

      - name: Commit and push
        run: |
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git config user.name "github-actions[bot]"
          git add gh-space-shooter.webp
          git diff --staged --quiet || git commit -m "Update space shooter animation"
          git push
```

Then add to your profile README:

```markdown
![GitHub Space Shooter](gh-space-shooter.webp)
```

## CLI Usage

```bash
pip install "git+https://github.com/LucasLimaT/readme-retro-space.git#subdirectory=gh-space-shooter"

# Generate WebP (recommended)
gh-space-shooter YOUR_USERNAME --output game.webp

# Generate GIF
gh-space-shooter YOUR_USERNAME --output game.gif

# Options
gh-space-shooter YOUR_USERNAME --fps 40            # frames per second (default: 40)
gh-space-shooter YOUR_USERNAME --max-frame 200     # limit number of frames
```

## GIF vs WebP

WebP is recommended for GitHub profile READMEs:
- 30–50% smaller file size
- Full color (no 256-color limit like GIF)
- Supported natively by GitHub

## License

MIT — Copyright (c) 2026 Zane Chen, Copyright (c) 2026 Lucas Taveira (modifications)
