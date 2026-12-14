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
from markupsafe import Markup, escape

# Configuration
CSV_FILE = 'ubuntu_laptops_compatability_data.csv'
OUTPUT_DIR = 'output'
TEMPLATES_DIR = 'templates'

URL_PATTERN = re.compile(r'https?://[^\s<>"]+')
TRAILING_PUNCTUATION = '.,;:!?)'

SOURCE_SUFFIX = ' (source URL or logic used) – e.g. '

# Hardware components with a compatibility description (and derived status) in the CSV
COMPONENT_COLUMNS = {
    'wifi': 'Ubuntu compatibility: WiFi',
    'touchpad': 'Ubuntu compatibility: Touchpad',
    'speakers': 'Ubuntu compatibility: Speakers',
    'microphone': 'Ubuntu compatibility: Microphone ',
    'thermal': 'Ubuntu compatibility: Thermal management ',
    'battery': 'Ubuntu compatibility: Battery life ',
}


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


def determine_status(text):
    """Determine a Works / Partial / Problematic / Unknown status from description text"""
    if not text or text.strip() == '':
        return 'Unknown'

    text_lower = text.lower()

    # Explicit status at the start of the text
    if text_lower.startswith('works'):
        return 'Works'
    elif text_lower.startswith('partial'):
        return 'Partial'
    elif text_lower.startswith('problematic') or text_lower.startswith('poor'):
        return 'Problematic'
    elif text_lower.startswith('excellent') or text_lower.startswith('good'):
        return 'Works'
    elif text_lower.startswith('fair'):
        return 'Partial'

    # Otherwise, look for tell-tale words (negative beats partial beats positive)
    positive_words = ['works', 'functional', 'supported', 'excellent', 'good']
    negative_words = ['not work', "doesn't work", 'broken', 'unsupported', 'poor', 'problematic']
    partial_words = ['partial', 'requires', 'may need', 'some issues', 'workaround']

    if any(word in text_lower for word in negative_words):
        return 'Problematic'
    elif any(word in text_lower for word in partial_words):
        return 'Partial'
    elif any(word in text_lower for word in positive_words):
        return 'Works'

    return 'Unknown'


def linkify_urls(text):
    """HTML-escape text and turn any URLs in it into links"""
    if not text:
        return Markup('')

    parts = []
    position = 0
    for match in URL_PATTERN.finditer(text):
        # Punctuation straight after a URL belongs to the sentence, not the link
        url = match.group(0).rstrip(TRAILING_PUNCTUATION)
        parts.append(escape(text[position:match.start()]))
        parts.append(Markup(
            '<a href="{0}" target="_blank" rel="noopener" '
            'class="text-blue-600 hover:text-blue-800 underline break-all">{0}</a>'
        ).format(url))
        position = match.start() + len(url)
    parts.append(escape(text[position:]))

    return Markup('').join(parts)


def format_text(text):
    """Format free text for HTML: escape it, link URLs and keep line breaks"""
    return linkify_urls(text).replace('\n', Markup('<br>'))


def get_field(row, column):
    """Return a stripped CSV value, or '' if the column is missing or empty"""
    return (row.get(column) or '').strip()


def get_source(row, column):
    """Return the source/reasoning for a compatibility column.

    Source columns are named after their component column, followed by a long
    example, e.g. "Ubuntu compatibility: WiFi (source URL or logic used) – e.g. ...",
    so match on the prefix rather than the exact (and inconsistent) full name.
    """
    prefix = column.strip() + SOURCE_SUFFIX
    for name, value in row.items():
        if name and name.startswith(prefix):
            return (value or '').strip()
    return ''


def parse_csv(csv_path=CSV_FILE):
    """Parse the CSV file and return a list of laptop dictionaries"""
    laptops = []

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            model = get_field(row, 'Model')

            # Skip empty rows
            if not model:
                continue

            year = get_field(row, 'Release year-month (e.g. 2015-01)')
            processor = get_field(row, 'Processor (make and model)')
            ram_upgradeable = get_field(row, 'Is RAM user-upgradable?')

            laptop = {
                'id': slugify(f"{model}-{year}"),
                'model': model,
                'year': year,
                'processor': processor,
                'processor_short': shorten_processor(processor),
                'disk_space': get_field(row, 'Range of disk space - e.g. 128GB-512GB  '),
                'ram_range': get_field(row, 'Range of RAM - e.g. 8-32GB '),
                'ram_upgradeable': ram_upgradeable,
                'ram_upgradeable_flag': yes_no_unknown(ram_upgradeable),
                'ports': get_field(row, 'Ports'),
                'case_material': get_field(row, 'Case material'),
                'charging': get_field(row, 'Charging mechanism (e.g. USB-C vs. barrel charger)'),
                'dimensions': get_field(row, 'Physical dimensions (cm)'),
                'review_url': get_field(row, 'URL of review on release'),
                'rating': get_field(row, 'Typical rating (number of stars) on release'),
                'other_compat': get_field(row, 'Ubuntu compatibility: Other '),
                'confidence': normalise_confidence(row.get('Confidence level on overall Ubuntu compatibility')),
            }

            for component, column in COMPONENT_COLUMNS.items():
                compat = get_field(row, column)
                laptop[f'{component}_compat'] = compat
                laptop[f'{component}_status'] = determine_status(compat)
                laptop[f'{component}_source'] = get_source(row, column)
            laptop['other_source'] = get_source(row, 'Ubuntu compatibility: Other ')

            reviews = get_field(row, 'Ubuntu compatibility: User reviews (one per line)')
            laptop['user_reviews'] = [review.strip() for review in reviews.split('\n') if review.strip()]

            # Note the trailing space in this column name: it's in the CSV header
            review_urls = get_field(row, 'Ubuntu compatibility: User reviews URLs (one or more) ')
            laptop['review_urls'] = [word for word in review_urls.split() if word.startswith('http')]

            laptops.append(laptop)

    return laptops


def generate_site(laptops, output_dir=OUTPUT_DIR):
    """Generate the static site into output_dir"""
    env = Environment(
        loader=FileSystemLoader(TEMPLATES_DIR),
        autoescape=select_autoescape(['html']),
    )
    env.filters['format_text'] = format_text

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
