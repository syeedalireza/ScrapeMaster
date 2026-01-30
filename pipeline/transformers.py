"""
Data format transformers for export
"""

import logging
import json
import csv
from typing import List, Dict, Any
from io import StringIO

logger = logging.getLogger(__name__)


class DataTransformer:
    """
    Transforms scraped data into various output formats
    """
    
    def to_json(self, items: List[Dict[str, Any]], pretty: bool = False) -> str:
        """
        Convert items to JSON string
        
        Args:
            items: List of items
            pretty: Whether to pretty-print JSON
            
        Returns:
            JSON string
        """
        indent = 2 if pretty else None
        return json.dumps(items, indent=indent, default=str)
    
    def to_csv(self, items: List[Dict[str, Any]]) -> str:
        """
        Convert items to CSV string
        
        Args:
            items: List of items
            
        Returns:
            CSV string
        """
        if not items:
            return ""
        
        # Flatten nested data
        flattened_items = [self._flatten_dict(item) for item in items]
        
        # Get all unique keys
        all_keys = set()
        for item in flattened_items:
            all_keys.update(item.keys())
        
        # Create CSV
        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=sorted(all_keys))
        writer.writeheader()
        writer.writerows(flattened_items)
        
        return output.getvalue()
    
    def to_parquet(self, items: List[Dict[str, Any]], output_file: str):
        """
        Convert items to Parquet format
        
        Args:
            items: List of items
            output_file: Output file path
        """
        import pandas as pd
        
        # Convert to DataFrame
        df = pd.DataFrame(items)
        
        # Write to Parquet
        df.to_parquet(output_file, engine='pyarrow', compression='snappy')
        logger.info(f"Saved {len(items)} items to {output_file}")
    
    def to_excel(self, items: List[Dict[str, Any]], output_file: str):
        """
        Convert items to Excel format
        
        Args:
            items: List of items
            output_file: Output file path
        """
        import pandas as pd
        
        df = pd.DataFrame(items)
        df.to_excel(output_file, index=False, engine='openpyxl')
        logger.info(f"Saved {len(items)} items to {output_file}")
    
    def _flatten_dict(self, d: Dict[str, Any], parent_key: str = '', sep: str = '_') -> Dict[str, Any]:
        """
        Flatten nested dictionary
        
        Args:
            d: Dictionary to flatten
            parent_key: Parent key name
            sep: Separator for nested keys
            
        Returns:
            Flattened dictionary
        """
        items = []
        
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            
            if isinstance(v, dict):
                items.extend(self._flatten_dict(v, new_key, sep=sep).items())
            elif isinstance(v, list):
                # Convert lists to comma-separated strings
                items.append((new_key, ', '.join(map(str, v))))
            else:
                items.append((new_key, v))
        
        return dict(items)
