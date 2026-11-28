from generate import generate_site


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
