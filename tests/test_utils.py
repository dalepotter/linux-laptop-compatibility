import pytest

from generate import (
    determine_status, format_text, linkify_urls, normalise_confidence, shorten_processor, slugify,
    yes_no_unknown,
)


@pytest.mark.parametrize('text, expected', [
    ('High', 'High'),
    ('high - certified by Ubuntu', 'High'),
    ('Medium', 'Medium'),
    ('Low (several reported issues)', 'Low'),
    ('', 'Unknown'),
    (None, 'Unknown'),
    ('not sure', 'Unknown'),
])
def test_normalise_confidence(text, expected):
    assert normalise_confidence(text) == expected


def test_shorten_processor_keeps_short_names():
    assert shorten_processor('Intel Core i7-1165G7') == 'Intel Core i7-1165G7'


def test_shorten_processor_drops_bracketed_details():
    assert shorten_processor('AMD Ryzen 7 5800U (8 cores, 16 threads)') == 'AMD Ryzen 7 5800U'


def test_shorten_processor_extracts_model_from_long_intel_names():
    long_name = 'Intel Core i7-1185G7 vPro 11th Generation with Iris Xe Graphics and more'
    assert shorten_processor(long_name) == 'Intel Core i7-1185G7'


def test_shorten_processor_truncates_other_long_names():
    long_name = 'Qualcomm Snapdragon X Elite X1E-78-100 twelve core processor with NPU'
    assert shorten_processor(long_name) == long_name[:47] + '...'


@pytest.mark.parametrize('empty', ['', None])
def test_shorten_processor_unknown_when_empty(empty):
    assert shorten_processor(empty) == 'Unknown'


@pytest.mark.parametrize('text, expected', [
    ('Yes (2x DDR4-3200 SODIMM slots)', 'Yes'),
    ('yes', 'Yes'),
    ('No (soldered to motherboard)', 'No'),
    ('', 'Unknown'),
    (None, 'Unknown'),
    ('Partially (one slot soldered)', 'Unknown'),
])
def test_yes_no_unknown(text, expected):
    assert yes_no_unknown(text) == expected


@pytest.mark.parametrize('text, expected', [
    ('Dell XPS 13', 'dell-xps-13'),
    ('ThinkPad X1 Carbon (Gen 9)', 'thinkpad-x1-carbon-gen-9'),
    ('HP  Spectre -- x360', 'hp-spectre-x360'),
    ('Framework Laptop 13-2021-08', 'framework-laptop-13-2021-08'),
    ('  -Trailing- ', 'trailing'),
])
def test_slugify(text, expected):
    assert slugify(text) == expected


@pytest.mark.parametrize('text, expected', [
    # Explicit status at the start
    ('Works out of the box', 'Works'),
    ('Partial - needs firmware', 'Partial'),
    ('Problematic on 20.04', 'Problematic'),
    ('Poor battery life', 'Problematic'),
    ('Excellent support', 'Works'),
    ('Good, with a recent kernel', 'Works'),
    ('Fair', 'Partial'),
    # Keyword fallbacks
    ('The Intel AX201 card is fully supported', 'Works'),
    ('Requires a kernel upgrade', 'Partial'),
    ('Bluetooth is broken after suspend', 'Problematic'),
    # Negative beats partial beats positive
    ('Supported, but some issues after suspend', 'Partial'),
    ('Supported in theory but does not work in practice', 'Problematic'),
    # Nothing to go on
    ('', 'Unknown'),
    ('   ', 'Unknown'),
    (None, 'Unknown'),
    ('Untested', 'Unknown'),
])
def test_determine_status(text, expected):
    assert determine_status(text) == expected


def test_linkify_urls_wraps_urls_in_links():
    html = linkify_urls('See https://wiki.ubuntu.com/XPS for details')
    assert html.startswith('See <a href="https://wiki.ubuntu.com/XPS"')
    assert '>https://wiki.ubuntu.com/XPS</a> for details' in html


def test_linkify_urls_keeps_trailing_punctuation_outside_the_link():
    html = linkify_urls('Fixed upstream (https://bugs.launchpad.net/123).')
    assert 'href="https://bugs.launchpad.net/123"' in html
    assert html.endswith('</a>).')


def test_linkify_urls_escapes_html():
    assert linkify_urls('<b>bold</b> & more') == '&lt;b&gt;bold&lt;/b&gt; &amp; more'


def test_linkify_urls_leaves_plain_text_alone():
    assert linkify_urls('Works out of the box') == 'Works out of the box'


@pytest.mark.parametrize('empty', ['', None])
def test_linkify_urls_empty(empty):
    assert linkify_urls(empty) == ''


def test_format_text_keeps_line_breaks():
    assert format_text('Line one\nLine two') == 'Line one<br>Line two'
