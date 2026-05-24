def format_currency(value):
    """Format a float as USD currency string."""
    if value is None:
        return '$0.00'
    return f'${value:,.2f}'


def format_number(value):
    """Format a number with commas."""
    if value is None:
        return '0'
    return f'{value:,}'


def slugify(text):
    import re
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_-]+', '-', text)
    return text
