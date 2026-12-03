#!/usr/bin/env python3
"""
Ubuntu Laptops Compatibility Static Site Generator
Generates a static website from ubuntu_laptops_compatability_data.csv
"""

import csv
import shutil
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

# Configuration
CSV_FILE = 'ubuntu_laptops_compatability_data.csv'
OUTPUT_DIR = 'output'
TEMPLATES_DIR = 'templates'


def normalise_confidence(text):
    """Reduce free-text confidence to High, Medium, Low or Unknown"""
    text = (text or '').lower()
    if 'high' in text:
        return 'High'
    if 'medium' in text:
        return 'Medium'
    if 'low' in text:
        return 'Low'
    return 'Unknown'


def parse_csv(csv_path=CSV_FILE):
    """Parse the CSV file and return a list of laptop dictionaries"""
    laptops = []

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            model = (row.get('Model') or '').strip()

            # Skip empty rows
            if not model:
                continue

            laptops.append({
                'model': model,
                'year': (row.get('Release year-month (e.g. 2015-01)') or '').strip(),
                'confidence': normalise_confidence(row.get('Confidence level on overall Ubuntu compatibility')),
            })

    return laptops


def generate_site(laptops, output_dir=OUTPUT_DIR):
    """Generate the static site into output_dir"""
    env = Environment(
        loader=FileSystemLoader(TEMPLATES_DIR),
        autoescape=select_autoescape(['html']),
    )

    output_path = Path(output_dir)
    if output_path.exists():
        shutil.rmtree(output_path)
    output_path.mkdir(parents=True)

    context = {
        'generation_date': datetime.now().strftime('%Y-%m-%d'),
        'root': '',
    }

    index_html = env.get_template('index.html').render(laptops=laptops, **context)
    (output_path / 'index.html').write_text(index_html, encoding='utf-8')

    return output_path


def main():
    """Main entry point"""
    laptops = parse_csv()
    print(f"Parsed {len(laptops)} laptops")
    output_path = generate_site(laptops)
    print(f"Site generated in {output_path.absolute()}")
    return 0


if __name__ == '__main__':
    exit(main())
