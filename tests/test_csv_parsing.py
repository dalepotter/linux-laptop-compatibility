from generate import parse_csv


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
