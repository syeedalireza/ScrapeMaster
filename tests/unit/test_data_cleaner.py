"""
Unit tests for DataCleaner
"""

import pytest
from pipeline.cleaners import DataCleaner


class TestDataCleaner:
    """Test suite for DataCleaner"""
    
    def test_clean_string_removes_whitespace(self):
        """Test that clean_string normalizes whitespace"""
        cleaner = DataCleaner()
        
        input_text = "  Hello   World  \n  "
        expected = "Hello World"
        
        result = cleaner._clean_string(input_text)
        assert result == expected
    
    def test_clean_string_removes_html_tags(self):
        """Test that clean_string removes HTML tags"""
        cleaner = DataCleaner()
        
        input_text = "<p>Hello <strong>World</strong></p>"
        expected = "Hello World"
        
        result = cleaner._clean_string(input_text)
        assert result == expected
    
    def test_clean_string_decodes_html_entities(self):
        """Test that clean_string decodes HTML entities"""
        cleaner = DataCleaner()
        
        input_text = "Hello&nbsp;&amp;&nbsp;World"
        expected = "Hello & World"
        
        result = cleaner._clean_string(input_text)
        assert result == expected
    
    def test_normalize_price(self):
        """Test price normalization"""
        cleaner = DataCleaner()
        
        test_cases = [
            ("$1,234.56", 1234.56),
            ("€999.99", 999.99),
            ("1234", 1234.0),
        ]
        
        for input_price, expected in test_cases:
            result = cleaner.normalize_price(input_price)
            assert result == expected
    
    def test_clean_item(self):
        """Test cleaning a complete item"""
        cleaner = DataCleaner()
        
        item = {
            "data": {
                "title": "  Product  Title  ",
                "description": "Some  description"
            }
        }
        
        result = cleaner.clean(item)
        
        assert result["data"]["title"] == "Product Title"
        assert result["data"]["description"] == "Some description"
