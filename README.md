# Ubuntu Laptops Compatibility Database

[![Tests](https://github.com/dalepotter/linux-laptop-compatibility/actions/workflows/test.yml/badge.svg)](https://github.com/dalepotter/linux-laptop-compatibility/actions/workflows/test.yml)

**Live site:** https://dalepotter.github.io/linux-laptop-compatibility/

A static site generator that transforms Ubuntu laptops compatibility data into an interactive, searchable website.

## Features

- Lists every laptop in `ubuntu_laptops_compatability_data.csv`, with its release year
- Shows how confident the data is that each laptop runs Ubuntu well (High / Medium / Low / Unknown)
- Shows each laptop's processor, shortened to stay readable
- Shows RAM range and whether RAM is user-upgradeable
- Shows the available disk space range
- A page for each laptop, linked from the list, with its full specifications
- Per-component Ubuntu compatibility on each laptop page (Works / Partial / Problematic / Unknown): WiFi, touchpad, speakers, microphone, thermals and battery, plus other notes
- URLs in compatibility notes are clickable, and multi-line notes keep their line breaks
- The source or reasoning behind each compatibility claim
- User reviews, with links to the full reviews

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Generate the site

```bash
python generate.py
xdg-open output/index.html  # macOS: open output/index.html
```

## Deployment

Every push to `main` runs the tests ("Run Tests" workflow). When they pass,
the "Deploy to GitHub Pages" workflow generates the site and publishes it.

## Testing

```bash
pytest
```
