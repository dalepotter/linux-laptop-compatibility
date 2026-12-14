import pytest

from generate import COMPONENT_COLUMNS, generate_site, parse_csv
from tests.factories import make_laptop


def test_generate_site_writes_index(temp_output_dir):
    generate_site([], temp_output_dir)
    assert (temp_output_dir / 'index.html').exists()


def test_index_has_site_title(temp_output_dir):
    generate_site([], temp_output_dir)
    html = (temp_output_dir / 'index.html').read_text()
    assert 'Ubuntu Laptops Compatibility' in html


def test_index_shows_generation_date(temp_output_dir):
    generate_site([], temp_output_dir)
    html = (temp_output_dir / 'index.html').read_text()
    assert 'Last updated:' in html


def test_generate_site_replaces_previous_output(temp_output_dir):
    stale = temp_output_dir / 'stale.html'
    stale.write_text('old')
    generate_site([], temp_output_dir)
    assert not stale.exists()


def test_index_has_one_row_per_laptop(temp_output_dir):
    laptops = parse_csv()
    generate_site(laptops, temp_output_dir)
    html = (temp_output_dir / 'index.html').read_text()
    assert html.count('class="laptop-row') == len(laptops)


def test_index_lists_laptop_models(temp_output_dir):
    generate_site([make_laptop(model='Dell XPS 13')], temp_output_dir)
    html = (temp_output_dir / 'index.html').read_text()
    assert 'Dell XPS 13' in html


def test_index_shows_release_year(temp_output_dir):
    generate_site([make_laptop(model='Dell XPS 13', year='2021-03')], temp_output_dir)
    html = (temp_output_dir / 'index.html').read_text()
    assert '2021-03' in html


def test_index_shows_confidence_badge(temp_output_dir):
    generate_site([make_laptop(model='Dell XPS 13', confidence='High')], temp_output_dir)
    html = (temp_output_dir / 'index.html').read_text()
    assert 'class="badge confidence-high">High<' in html


def test_index_shows_short_processor(temp_output_dir):
    laptop = make_laptop(model='Dell XPS 13', processor_short='Intel Core i7-1165G7')
    generate_site([laptop], temp_output_dir)
    html = (temp_output_dir / 'index.html').read_text()
    assert 'Intel Core i7-1165G7' in html


def test_index_shows_ram_and_upgradeability(temp_output_dir):
    laptops = [
        make_laptop(model='Upgradeable', ram_range='8GB-64GB', ram_upgradeable_flag='Yes'),
        make_laptop(model='Soldered', ram_range='8GB-16GB', ram_upgradeable_flag='No'),
    ]
    generate_site(laptops, temp_output_dir)
    html = (temp_output_dir / 'index.html').read_text()
    assert '8GB-64GB' in html
    assert '✓' in html
    assert '✗' in html


def test_index_shows_disk_space(temp_output_dir):
    generate_site([make_laptop(model='Dell XPS 13', disk_space='256GB-2TB')], temp_output_dir)
    html = (temp_output_dir / 'index.html').read_text()
    assert '256GB-2TB' in html


def test_a_page_is_generated_for_each_laptop(temp_output_dir):
    laptops = parse_csv()
    generate_site(laptops, temp_output_dir)
    for laptop in laptops:
        assert (temp_output_dir / 'laptops' / f"{laptop['id']}.html").exists()


def test_index_links_to_laptop_pages(temp_output_dir):
    generate_site([make_laptop(id='dell-xps-13-2021-03')], temp_output_dir)
    html = (temp_output_dir / 'index.html').read_text()
    assert 'href="laptops/dell-xps-13-2021-03.html"' in html


def test_laptop_page_shows_model_and_year(temp_output_dir):
    generate_site([make_laptop(id='dell-xps', model='Dell XPS 13', year='2021-03')], temp_output_dir)
    html = (temp_output_dir / 'laptops' / 'dell-xps.html').read_text()
    assert 'Dell XPS 13' in html
    assert 'Released 2021-03' in html


def test_laptop_page_links_back_to_list(temp_output_dir):
    generate_site([make_laptop(id='dell-xps')], temp_output_dir)
    html = (temp_output_dir / 'laptops' / 'dell-xps.html').read_text()
    assert 'href="../index.html"' in html


def test_laptop_page_shows_full_specs(temp_output_dir):
    laptop = make_laptop(
        id='dell-xps', processor='Intel Core i7-1165G7 (4 cores)', ram_range='8GB-32GB',
        disk_space='256GB-2TB', ram_upgradeable='No (soldered)', ports='2x Thunderbolt 4',
        case_material='Aluminium', charging='USB-C', dimensions='29.6 x 19.9 x 1.5',
    )
    generate_site([laptop], temp_output_dir)
    html = (temp_output_dir / 'laptops' / 'dell-xps.html').read_text()
    for value in ('Intel Core i7-1165G7 (4 cores)', '8GB-32GB', '256GB-2TB', 'No (soldered)',
                  '2x Thunderbolt 4', 'Aluminium', 'USB-C', '29.6 x 19.9 x 1.5'):
        assert value in html


def test_laptop_page_links_launch_review(temp_output_dir):
    laptop = make_laptop(id='dell-xps', review_url='https://example.com/review', rating='4.5/5')
    generate_site([laptop], temp_output_dir)
    html = (temp_output_dir / 'laptops' / 'dell-xps.html').read_text()
    assert 'href="https://example.com/review"' in html
    assert '4.5/5' in html


def test_laptop_page_shows_wifi_status_and_notes(temp_output_dir):
    laptop = make_laptop(id='dell-xps', wifi_status='Partial', wifi_compat='Needs newer firmware')
    generate_site([laptop], temp_output_dir)
    html = (temp_output_dir / 'laptops' / 'dell-xps.html').read_text()
    assert 'class="badge status-partial">Partial<' in html
    assert 'Needs newer firmware' in html


@pytest.mark.parametrize('component', COMPONENT_COLUMNS)
def test_laptop_page_shows_each_component(temp_output_dir, component):
    laptop = make_laptop(id='dell-xps', **{
        f'{component}_status': 'Problematic',
        f'{component}_compat': f'{component} notes',
    })
    generate_site([laptop], temp_output_dir)
    html = (temp_output_dir / 'laptops' / 'dell-xps.html').read_text()
    assert 'class="badge status-problematic">Problematic<' in html
    assert f'{component} notes' in html


def test_other_notes_only_shown_when_present(temp_output_dir):
    laptops = [make_laptop(id='with', other_compat='Fingerprint reader unsupported'), make_laptop(id='without')]
    generate_site(laptops, temp_output_dir)
    assert 'Other Compatibility Notes' in (temp_output_dir / 'laptops' / 'with.html').read_text()
    assert 'Other Compatibility Notes' not in (temp_output_dir / 'laptops' / 'without.html').read_text()


def test_laptop_page_links_urls_in_notes(temp_output_dir):
    laptop = make_laptop(id='dell-xps', wifi_compat='Works.\nSee https://example.com/wifi')
    generate_site([laptop], temp_output_dir)
    html = (temp_output_dir / 'laptops' / 'dell-xps.html').read_text()
    assert 'Works.<br>See <a href="https://example.com/wifi"' in html


def test_laptop_page_shows_sources(temp_output_dir):
    laptop = make_laptop(id='dell-xps', wifi_source='https://example.com/wifi-source')
    generate_site([laptop], temp_output_dir)
    html = (temp_output_dir / 'laptops' / 'dell-xps.html').read_text()
    assert 'View Sources & Technical Details' in html
    assert 'href="https://example.com/wifi-source"' in html


def test_laptop_page_hides_sources_when_missing(temp_output_dir):
    generate_site([make_laptop(id='dell-xps')], temp_output_dir)
    html = (temp_output_dir / 'laptops' / 'dell-xps.html').read_text()
    assert 'View Sources & Technical Details' not in html


def test_laptop_page_shows_user_reviews(temp_output_dir):
    laptop = make_laptop(id='dell-xps', user_reviews=['Great on 22.04'], review_urls=['https://example.com/r1'])
    generate_site([laptop], temp_output_dir)
    html = (temp_output_dir / 'laptops' / 'dell-xps.html').read_text()
    assert 'User Reviews' in html
    assert 'Great on 22.04' in html
    assert 'href="https://example.com/r1"' in html


def test_laptop_page_without_reviews_has_no_reviews_section(temp_output_dir):
    generate_site([make_laptop(id='dell-xps', user_reviews=[])], temp_output_dir)
    html = (temp_output_dir / 'laptops' / 'dell-xps.html').read_text()
    assert 'User Reviews' not in html
