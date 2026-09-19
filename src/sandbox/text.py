import re
import unicodedata


def slugify(value: str) -> str:
    """
    Convert a string to a URL-friendly slug.
    
    Lowercases the input, replaces any run of non-alphanumeric characters
    with a single hyphen, and strips leading/trailing hyphens.
    
    Args:
        value: The string to slugify
        
    Returns:
        The slugified string
        
    Examples:
        >>> slugify("Hello World")
        'hello-world'
        >>> slugify("  A--B  ")
        'a-b'
        >>> slugify("")
        ''
    """
    # Normalize unicode characters (convert accented chars to ASCII equivalents)
    value = unicodedata.normalize('NFKD', value)
    value = value.encode('ascii', 'ignore').decode('ascii')
    
    # Lowercase the string
    value = value.lower()
    
    # Replace any run of non-alphanumeric characters with a single hyphen
    value = re.sub(r'[^a-z0-9]+', '-', value)
    
    # Strip leading/trailing hyphens
    value = value.strip('-')
    
    return value
