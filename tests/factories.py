from generate import slugify


def make_laptop(**fields):
    """Build a laptop dict for template tests: just the fields a test cares about, plus an id"""
    fields.setdefault('model', 'Test Laptop')
    fields.setdefault('id', slugify(fields['model']))
    return fields
