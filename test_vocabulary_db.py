"""Quick test of vocabulary database implementation."""

import asyncio
import tempfile
import os
from uuid import uuid4
from datetime import datetime

from brij_translator.database import VocabularyDatabase
from brij_translator.models.vocabulary import VocabularyEntry, SearchFilters
from brij_translator.models.base import VocabularyCategory


async def test_basic_operations():
    """Test basic database operations."""
    # Create temporary database
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        # Initialize database
        db = VocabularyDatabase(db_path)
        await db.initialize()
        
        # Create test entry
        test_entry = VocabularyEntry(
            id=str(uuid4()),
            brij_term="राधे राधे",
            hindi_translation="राधे राधे (अभिवादन)",
            english_translation="Radhe Radhe (greeting)",
            category=VocabularyCategory.DEVOTIONAL,
            subcategory="greetings",
            tags=["greeting", "devotional", "common"],
            confidence=0.8,
            verified=True
        )
        
        # Test add operation
        await db.add_term(test_entry)
        print("✓ Successfully added vocabulary entry")
        
        # Test search operation
        filters = SearchFilters(categories=[VocabularyCategory.DEVOTIONAL])
        results = await db.search_terms("राधे", filters)
        
        if results:
            print(f"✓ Search found {len(results)} results")
            print(f"  First result: {results[0].brij_term} -> {results[0].english_translation}")
        else:
            print("✗ Search returned no results")
        
        # Test category retrieval
        devotional_terms = await db.get_terms_by_category(VocabularyCategory.DEVOTIONAL)
        print(f"✓ Found {len(devotional_terms)} devotional terms")
        
        # Test unknown term flagging
        await db.flag_unknown_term("अज्ञात शब्द", "test context")
        print("✓ Successfully flagged unknown term")
        
        await db.close()
        print("✓ Database operations completed successfully")
        
    finally:
        # Clean up
        if os.path.exists(db_path):
            os.unlink(db_path)


if __name__ == "__main__":
    asyncio.run(test_basic_operations())