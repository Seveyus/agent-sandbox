import pytest
from sandbox.text import slugify


def test_slugify_hello_world():
    """Test basic slugification of 'Hello World'"""
    assert slugify("Hello World") == "hello-world"


def test_slugify_with_extra_spaces_and_hyphens():
    """Test slugification with leading/trailing spaces and multiple hyphens"""
    assert slugify("  A--B  ") == "a-b"


def test_slugify_empty_string():
    """Test slugification of empty string"""
    assert slugify("") == ""


def test_slugify_accented_characters():
    """Test slugification handles accented characters"""
    assert slugify("café") == "cafe"
    assert slugify("naïve") == "naive"
    assert slugify("Ñoño") == "nono"
    assert slugify("Zürich") == "zurich"


def test_slugify_multiple_special_characters():
    """Test that runs of special characters become single hyphens"""
    assert slugify("foo!!!bar???baz") == "foo-bar-baz"
    assert slugify("test___case") == "test-case"


def test_slugify_only_special_characters():
    """Test string with only special characters results in empty string"""
    assert slugify("!!!") == ""
    assert slugify("---") == ""
    assert slugify("   ") == ""


def test_slugify_numbers():
    """Test that numbers are preserved"""
    assert slugify("test123") == "test123"
    assert slugify("2024-01-01") == "2024-01-01"


def test_slugify_mixed_case():
    """Test that mixed case is lowercased"""
    assert slugify("CamelCase") == "camelcase"
    assert slugify("UPPERCASE") == "uppercase"
