# Ubuntu Laptops Compatibility Database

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
