def chunk(items: list, size: int) -> list[list]:
    """
    Split a list into consecutive sublists of at most `size` elements.
    
    Args:
        items: The list to split into chunks
        size: Maximum number of elements per chunk
        
    Returns:
        A list of sublists, each containing at most `size` elements
        
    Raises:
        ValueError: If size < 1
        
    Examples:
        >>> chunk([1, 2, 3, 4, 5], 2)
        [[1, 2], [3, 4], [5]]
        >>> chunk([], 3)
        []
    """
    if size < 1:
        raise ValueError("size must be at least 1")
    
    result = []
    for i in range(0, len(items), size):
        result.append(items[i:i + size])
    
    return result
