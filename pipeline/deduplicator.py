"""
Duplicate detection and removal
"""

import logging
import hashlib
import json
from typing import Dict, Any, List, Set

logger = logging.getLogger(__name__)


class Deduplicator:
    """
    Detects and removes duplicate scraped items
    """
    
    def __init__(self):
        self.seen_hashes: Set[str] = set()
        self.duplicate_count = 0
    
    def is_duplicate(self, item: Dict[str, Any]) -> bool:
        """
        Check if item is a duplicate
        
        Args:
            item: Item to check
            
        Returns:
            True if duplicate, False otherwise
        """
        item_hash = self._hash_item(item)
        
        if item_hash in self.seen_hashes:
            self.duplicate_count += 1
            logger.debug(f"Duplicate detected: {item_hash[:16]}...")
            return True
        
        self.seen_hashes.add(item_hash)
        return False
    
    def filter_duplicates(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filter duplicates from a list of items
        
        Args:
            items: List of items to filter
            
        Returns:
            List of unique items
        """
        unique_items = []
        
        for item in items:
            if not self.is_duplicate(item):
                unique_items.append(item)
        
        logger.info(f"Filtered {self.duplicate_count} duplicates, {len(unique_items)} unique items remain")
        
        return unique_items
    
    def _hash_item(self, item: Dict[str, Any]) -> str:
        """
        Generate hash for an item
        
        Args:
            item: Item to hash
            
        Returns:
            SHA256 hash string
        """
        # Extract just the data field for hashing
        data_to_hash = item.get("data", {})
        
        # Sort keys for consistent hashing
        json_str = json.dumps(data_to_hash, sort_keys=True)
        
        # Generate hash
        return hashlib.sha256(json_str.encode()).hexdigest()
    
    def _hash_by_url(self, item: Dict[str, Any]) -> str:
        """Generate hash based on URL only"""
        url = item.get("url", "")
        return hashlib.sha256(url.encode()).hexdigest()
    
    def get_stats(self) -> Dict[str, int]:
        """Get deduplication statistics"""
        return {
            "unique_items": len(self.seen_hashes),
            "duplicates_found": self.duplicate_count
        }
    
    def reset(self):
        """Reset deduplication state"""
        self.seen_hashes.clear()
        self.duplicate_count = 0
        logger.info("Deduplicator reset")
