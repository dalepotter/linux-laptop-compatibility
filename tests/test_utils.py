import pytest

from generate import normalise_confidence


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
