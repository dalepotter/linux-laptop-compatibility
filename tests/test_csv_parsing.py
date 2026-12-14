import csv

import pytest

from generate import COMPONENT_COLUMNS, parse_csv


def test_parse_csv_returns_laptops():
    laptops = parse_csv()
    assert isinstance(laptops, list)
    assert len(laptops) > 0


def test_every_laptop_has_a_model():
    for laptop in parse_csv():
        assert laptop['model'] != ''


def test_model_is_stripped(make_csv):
    laptops = parse_csv(make_csv([{'Model': '  Dell XPS 13  '}]))
    assert laptops[0]['model'] == 'Dell XPS 13'


def test_rows_without_a_model_are_skipped(make_csv):
    path = make_csv([{'Model': 'Dell XPS 13'}, {'Model': ''}, {'Model': '   '}])
    assert [laptop['model'] for laptop in parse_csv(path)] == ['Dell XPS 13']


def test_year_is_parsed(make_csv):
    path = make_csv([{'Model': 'Dell XPS 13', 'Release year-month (e.g. 2015-01)': ' 2021-03 '}])
    assert parse_csv(path)[0]['year'] == '2021-03'


def test_missing_year_is_empty(make_csv):
    path = make_csv([{'Model': 'Dell XPS 13', 'Release year-month (e.g. 2015-01)': ''}])
    assert parse_csv(path)[0]['year'] == ''


def test_every_laptop_has_a_normalised_confidence():
    for laptop in parse_csv():
        assert laptop['confidence'] in ('High', 'Medium', 'Low', 'Unknown')


def test_processor_is_parsed_and_shortened(make_csv):
    path = make_csv([{'Model': 'Dell XPS 13', 'Processor (make and model)': 'Intel Core i7-1165G7 (4 cores)'}])
    laptop = parse_csv(path)[0]
    assert laptop['processor'] == 'Intel Core i7-1165G7 (4 cores)'
    assert laptop['processor_short'] == 'Intel Core i7-1165G7'


def test_ram_fields_are_parsed(make_csv):
    path = make_csv([{
        'Model': 'Dell XPS 13',
        'Range of RAM - e.g. 8-32GB ': '8GB-32GB',
        'Is RAM user-upgradable?': 'No (soldered to motherboard)',
    }])
    laptop = parse_csv(path)[0]
    assert laptop['ram_range'] == '8GB-32GB'
    assert laptop['ram_upgradeable'] == 'No (soldered to motherboard)'
    assert laptop['ram_upgradeable_flag'] == 'No'


def test_disk_space_is_parsed(make_csv):
    path = make_csv([{'Model': 'Dell XPS 13', 'Range of disk space - e.g. 128GB-512GB  ': ' 256GB-2TB '}])
    assert parse_csv(path)[0]['disk_space'] == '256GB-2TB'


def test_id_is_slug_of_model_and_year(make_csv):
    path = make_csv([{'Model': 'Dell XPS 13', 'Release year-month (e.g. 2015-01)': '2021-03'}])
    assert parse_csv(path)[0]['id'] == 'dell-xps-13-2021-03'


def test_laptop_ids_are_unique():
    ids = [laptop['id'] for laptop in parse_csv()]
    assert len(ids) == len(set(ids))


def test_spec_fields_are_parsed(make_csv):
    path = make_csv([{
        'Model': 'Dell XPS 13',
        'Ports': '2x Thunderbolt 4',
        'Case material': 'Aluminium',
        'Charging mechanism (e.g. USB-C vs. barrel charger)': 'USB-C',
        'Physical dimensions (cm)': '29.6 x 19.9 x 1.5',
        'URL of review on release': 'https://example.com/review',
        'Typical rating (number of stars) on release': '4.5/5',
    }])
    laptop = parse_csv(path)[0]
    assert laptop['ports'] == '2x Thunderbolt 4'
    assert laptop['case_material'] == 'Aluminium'
    assert laptop['charging'] == 'USB-C'
    assert laptop['dimensions'] == '29.6 x 19.9 x 1.5'
    assert laptop['review_url'] == 'https://example.com/review'
    assert laptop['rating'] == '4.5/5'


def test_missing_columns_parse_as_empty_strings(make_csv):
    laptop = parse_csv(make_csv([{'Model': 'Dell XPS 13'}]))[0]
    for field in ('year', 'processor', 'disk_space', 'ram_range', 'ports', 'charging', 'rating'):
        assert laptop[field] == ''


def test_wifi_compatibility_is_parsed(make_csv):
    path = make_csv([{'Model': 'Dell XPS 13', 'Ubuntu compatibility: WiFi': 'Works out of the box'}])
    laptop = parse_csv(path)[0]
    assert laptop['wifi_compat'] == 'Works out of the box'
    assert laptop['wifi_status'] == 'Works'


@pytest.mark.parametrize('component, column', COMPONENT_COLUMNS.items())
def test_component_compatibility_is_parsed(make_csv, component, column):
    path = make_csv([{'Model': 'Dell XPS 13', column: 'Partial - needs a newer kernel'}])
    laptop = parse_csv(path)[0]
    assert laptop[f'{component}_compat'] == 'Partial - needs a newer kernel'
    assert laptop[f'{component}_status'] == 'Partial'


def test_component_columns_exist_in_the_data_file():
    with open('ubuntu_laptops_compatability_data.csv', encoding='utf-8') as f:
        header = f.readline()
    for column in COMPONENT_COLUMNS.values():
        assert f'"{column}"' in header


def test_other_notes_are_parsed(make_csv):
    path = make_csv([{'Model': 'Dell XPS 13', 'Ubuntu compatibility: Other ': 'Fingerprint reader unsupported'}])
    assert parse_csv(path)[0]['other_compat'] == 'Fingerprint reader unsupported'


@pytest.mark.parametrize('component, column', COMPONENT_COLUMNS.items())
def test_component_source_is_parsed(make_csv, component, column):
    source_column = column.strip() + ' (source URL or logic used) – e.g. anything'
    path = make_csv([{'Model': 'Dell XPS 13', column: 'Works', source_column: 'https://example.com/source'}])
    assert parse_csv(path)[0][f'{component}_source'] == 'https://example.com/source'


def test_missing_source_is_empty(make_csv):
    assert parse_csv(make_csv([{'Model': 'Dell XPS 13'}]))[0]['wifi_source'] == ''


def test_data_file_has_no_duplicate_columns():
    with open('ubuntu_laptops_compatability_data.csv', encoding='utf-8') as f:
        header = next(csv.reader(f))
    assert len(header) == len(set(header))


def test_every_component_has_a_source_column_in_the_data_file():
    with open('ubuntu_laptops_compatability_data.csv', encoding='utf-8') as f:
        header = next(csv.reader(f))
    for column in list(COMPONENT_COLUMNS.values()) + ['Ubuntu compatibility: Other ']:
        prefix = column.strip() + ' (source URL or logic used)'
        assert any(name.startswith(prefix) for name in header), prefix


def test_user_reviews_are_split_one_per_line(make_csv):
    path = make_csv([{
        'Model': 'Dell XPS 13',
        'Ubuntu compatibility: User reviews (one per line)': 'Great on 22.04\n\n  Fan is loud  \n',
    }])
    assert parse_csv(path)[0]['user_reviews'] == ['Great on 22.04', 'Fan is loud']


def test_review_urls_keep_only_links(make_csv):
    path = make_csv([{
        'Model': 'Dell XPS 13',
        'Ubuntu compatibility: User reviews URLs (one or more) ': 'https://a.example and http://b.example\nnot-a-url',
    }])
    assert parse_csv(path)[0]['review_urls'] == ['https://a.example', 'http://b.example']


def test_review_urls_are_found_in_the_data_file():
    assert any(laptop['review_urls'] for laptop in parse_csv())
