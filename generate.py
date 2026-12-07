#!/usr/bin/env python3
"""
Ubuntu Laptops Compatibility Static Site Generator
Generates a static website from ubuntu_laptops_compatability_data.csv
"""

import csv
import re
import shutil
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

# Configuration
CSV_FILE = 'ubuntu_laptops_compatability_data.csv'
OUTPUT_DIR = 'output'
TEMPLATES_DIR = 'templates'


def slugify(text):
    """Convert text to a URL-friendly slug"""
    text = text.lower()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    return text.strip('-')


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


def shorten_processor(processor):
    """Create a shortened processor name for table display"""
    if not processor:
        return 'Unknown'

    # Drop anything in brackets, e.g. "(8 cores, up to 4.7GHz)"
    processor = processor.split('(')[0].strip()

    if len(processor) > 50:
        match = re.search(r'(Intel Core [^ ]+|AMD Ryzen [^ ]+)', processor)
        if match:
            return match.group(1)
        return processor[:47] + '...'

    return processor


def yes_no_unknown(text):
    """Reduce free text such as "Yes (2x SODIMM slots)" to Yes, No or Unknown"""
    text = (text or '').strip().lower()
    if text.startswith('yes'):
        return 'Yes'
    if text.startswith('no'):
        return 'No'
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

            year = (row.get('Release year-month (e.g. 2015-01)') or '').strip()
            processor = (row.get('Processor (make and model)') or '').strip()

            laptops.append({
                'id': slugify(f"{model}-{year}"),
                'model': model,
                'year': year,
                'processor': processor,
                'processor_short': shorten_processor(processor),
                'disk_space': (row.get('Range of disk space - e.g. 128GB-512GB  ') or '').strip(),
                'ram_range': (row.get('Range of RAM - e.g. 8-32GB ') or '').strip(),
                'ram_upgradeable': (row.get('Is RAM user-upgradable?') or '').strip(),
                'ram_upgradeable_flag': yes_no_unknown(row.get('Is RAM user-upgradable?')),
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
    (output_path / 'laptops').mkdir()

    # `root` is the relative path from a page back to the site root, so links
    # and assets work from sub-directories and under the GitHub Pages sub-path
    generation_date = datetime.now().strftime('%Y-%m-%d')

    index_html = env.get_template('index.html').render(
        laptops=laptops, generation_date=generation_date, root='')
    (output_path / 'index.html').write_text(index_html, encoding='utf-8')

    laptop_template = env.get_template('laptop.html')
    for laptop in laptops:
        laptop_html = laptop_template.render(
            laptop=laptop, generation_date=generation_date, root='../')
        (output_path / 'laptops' / f"{laptop['id']}.html").write_text(laptop_html, encoding='utf-8')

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
