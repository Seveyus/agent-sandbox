import pytest
from sandbox.lists import chunk


def test_chunk_basic():
    """Test basic chunking with evenly divisible list."""
    assert chunk([1, 2, 3, 4], 2) == [[1, 2], [3, 4]]


def test_chunk_with_remainder():
    """Test chunking with a remainder element."""
    assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]


def test_chunk_empty_list():
    """Test chunking an empty list."""
    assert chunk([], 3) == []


def test_chunk_size_larger_than_list():
    """Test when chunk size is larger than the list."""
    assert chunk([1, 2, 3], 5) == [[1, 2, 3]]


def test_chunk_size_one():
    """Test chunking with size 1."""
    assert chunk([1, 2, 3], 1) == [[1], [2], [3]]


def test_chunk_size_equal_to_list():
    """Test when chunk size equals list length."""
    assert chunk([1, 2, 3], 3) == [[1, 2, 3]]


def test_chunk_invalid_size_zero():
    """Test that size 0 raises ValueError."""
    with pytest.raises(ValueError, match="size must be at least 1"):
        chunk([1, 2, 3], 0)


def test_chunk_invalid_size_negative():
    """Test that negative size raises ValueError."""
    with pytest.raises(ValueError, match="size must be at least 1"):
        chunk([1, 2, 3], -1)
