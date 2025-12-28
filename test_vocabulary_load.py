#!/usr/bin/env python3
"""
Simple test script to load vocabulary data.
"""

import json
import sys
from pathlib import Path

def test_vocabulary_files():
    """Test loading vocabulary files."""
    print("🧪 Testing Vocabulary Files...")
    
    # List of vocabulary files to test
    vocabulary_files = [
        "brij_conversational_phrases.json",
        "brij_radha_expressions.json", 
        "brij_vrindavan_guidance.json",
        "brij_saint_teachings.json",
        "brij_saint_warnings.json",
        "brij_general_warnings.json",
        "data/dictionary.json"
    ]
    
    total_terms = 0
    
    for file_path in vocabulary_files:
        if Path(file_path).exists():
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                if isinstance(data, list):
                    count = len(data)
                    print(f"✅ {file_path}: {count} terms")
                    total_terms += count
                elif isinstance(data, dict):
                    if "vocabulary" in data:
                        count = len(data["vocabulary"])
                        print(f"✅ {file_path}: {count} terms (vocabulary format)")
                        total_terms += count
                    else:
                        # Dictionary format like dictionary.json
                        count = 0
                        for section, items in data.items():
                            if isinstance(items, dict):
                                count += len(items)
                        print(f"✅ {file_path}: {count} terms (dictionary format)")
                        total_terms += count
                        
            except Exception as e:
                print(f"❌ {file_path}: Error - {str(e)}")
        else:
            print(f"⚠️  {file_path}: File not found")
    
    print(f"\n📊 Total vocabulary terms available: {total_terms}")
    return total_terms > 0

if __name__ == "__main__":
    success = test_vocabulary_files()
    print(f"\n{'✅ Test passed!' if success else '❌ Test failed!'}")
    sys.exit(0 if success else 1)