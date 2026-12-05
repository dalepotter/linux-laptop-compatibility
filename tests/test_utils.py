import pytest

from generate import normalise_confidence, shorten_processor, yes_no_unknown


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
