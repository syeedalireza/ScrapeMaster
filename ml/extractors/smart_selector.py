"""
Smart selector using ML to automatically detect data patterns
"""

import logging
import re
from typing import Dict, Any, List
from bs4 import BeautifulSoup
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


class SmartExtractor:
    """
    Uses ML and heuristics to automatically extract structured data from HTML
    """
    
    # Patterns for common data types
    PATTERNS = {
        "price": [
            r"\$\s*\d+(?:,\d{3})*(?:\.\d{2})?",
            r"€\s*\d+(?:,\d{3})*(?:\.\d{2})?",
            r"£\s*\d+(?:,\d{3})*(?:\.\d{2})?",
            r"\d+(?:,\d{3})*(?:\.\d{2})?\s*(?:USD|EUR|GBP)",
        ],
        "email": [
            r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
        ],
        "phone": [
            r"\+?\d{1,3}[-.\s]?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}",
        ],
        "date": [
            r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}",
            r"\d{4}[/-]\d{1,2}[/-]\d{1,2}",
            r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4}",
        ],
    }
    
    # Common field name indicators
    FIELD_INDICATORS = {
        "title": ["title", "name", "heading", "h1", "product-title"],
        "description": ["description", "desc", "summary", "content", "body"],
        "price": ["price", "cost", "amount", "value"],
        "image": ["image", "img", "picture", "photo"],
        "author": ["author", "by", "written-by", "posted-by"],
        "category": ["category", "tag", "type", "section"],
    }
    
    def __init__(self):
        logger.info("Initialized SmartExtractor")
    
    def extract(self, html_content: str, url: str) -> Dict[str, Any]:
        """
        Extract structured data from HTML content
        
        Args:
            html_content: HTML content to analyze
            url: Source URL (for context)
            
        Returns:
            Dictionary of extracted data
        """
        logger.info(f"Extracting data from {url}")
        
        soup = BeautifulSoup(html_content, 'lxml')
        
        extracted_data = {
            "title": self._extract_title(soup),
            "description": self._extract_description(soup),
            "metadata": self._extract_metadata(soup),
        }
        
        # Extract data by patterns
        text_content = soup.get_text()
        
        for field_type, patterns in self.PATTERNS.items():
            extracted_data[field_type] = self._extract_by_pattern(text_content, patterns)
        
        # Extract structured data (JSON-LD, microdata)
        structured = self._extract_structured_data(soup)
        if structured:
            extracted_data["structured"] = structured
        
        # Extract semantic fields
        semantic_data = self._extract_semantic_fields(soup)
        extracted_data.update(semantic_data)
        
        # Clean empty values
        extracted_data = {k: v for k, v in extracted_data.items() if v}
        
        logger.info(f"Extracted {len(extracted_data)} fields")
        
        return extracted_data
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title"""
        # Try various title sources
        for selector in ["h1", "title", ".page-title", "#title", "[class*='title']"]:
            element = soup.select_one(selector)
            if element:
                return element.get_text(strip=True)
        return ""
    
    def _extract_description(self, soup: BeautifulSoup) -> str:
        """Extract description or main content"""
        # Try meta description
        meta_desc = soup.find("meta", {"name": "description"})
        if meta_desc and meta_desc.get("content"):
            return meta_desc["content"]
        
        # Try article or main content
        for selector in ["article", "main", ".content", "#content"]:
            element = soup.select_one(selector)
            if element:
                paragraphs = element.find_all("p", limit=3)
                return " ".join(p.get_text(strip=True) for p in paragraphs)
        
        return ""
    
    def _extract_metadata(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract meta tags"""
        metadata = {}
        
        for meta in soup.find_all("meta"):
            name = meta.get("name") or meta.get("property")
            content = meta.get("content")
            
            if name and content:
                metadata[name] = content
        
        return metadata
    
    def _extract_by_pattern(self, text: str, patterns: List[str]) -> List[str]:
        """Extract data matching regex patterns"""
        results = []
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            results.extend(matches)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_results = []
        for item in results:
            if item not in seen:
                seen.add(item)
                unique_results.append(item)
        
        return unique_results[:5]  # Limit to top 5
    
    def _extract_structured_data(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract JSON-LD structured data"""
        import json
        
        scripts = soup.find_all("script", {"type": "application/ld+json"})
        
        structured_data = []
        for script in scripts:
            try:
                data = json.loads(script.string)
                structured_data.append(data)
            except:
                continue
        
        return structured_data if structured_data else {}
    
    def _extract_semantic_fields(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract fields based on semantic class/id names"""
        semantic_data = {}
        
        for field_type, indicators in self.FIELD_INDICATORS.items():
            # Skip if already extracted
            if field_type in semantic_data:
                continue
            
            for indicator in indicators:
                # Try class names
                elements = soup.find_all(class_=re.compile(indicator, re.I))
                if elements:
                    semantic_data[field_type] = [el.get_text(strip=True) for el in elements[:3]]
                    break
                
                # Try id
                element = soup.find(id=re.compile(indicator, re.I))
                if element:
                    semantic_data[field_type] = element.get_text(strip=True)
                    break
        
        return semantic_data
    
    def classify_page_type(self, html_content: str) -> str:
        """
        Classify the type of page (product, article, listing, etc.)
        
        Args:
            html_content: HTML content
            
        Returns:
            Page type classification
        """
        soup = BeautifulSoup(html_content, 'lxml')
        
        # Check for e-commerce indicators
        if soup.find(class_=re.compile(r"product|cart|price|buy", re.I)):
            return "product"
        
        # Check for article indicators
        if soup.find("article") or soup.find(class_=re.compile(r"article|post|blog", re.I)):
            return "article"
        
        # Check for listing indicators
        if len(soup.find_all(class_=re.compile(r"item|card|listing", re.I))) > 5:
            return "listing"
        
        return "generic"
