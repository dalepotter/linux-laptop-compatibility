# Ubuntu Laptops Compatibility Database

[![Tests](https://github.com/dalepotter/linux-laptop-compatibility/actions/workflows/test.yml/badge.svg)](https://github.com/dalepotter/linux-laptop-compatibility/actions/workflows/test.yml)

A static site generator that transforms Ubuntu laptops compatibility data into an interactive, searchable website.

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

## Testing

```bash
pytest
```
