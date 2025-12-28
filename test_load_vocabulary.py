#!/usr/bin/env python3
"""
Simple test script to load vocabulary from product.md and test translation.
"""

import asyncio
import sys
from pathlib import Path

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent))

from brij_translator.database.vocabulary_db import VocabularyDatabase
from brij_translator.vocabulary.vocabulary_loader import VocabularyLoader
from brij_translator.translation.translation_system import TranslationSystem


async def main():
    """Test vocabulary loading and translation."""
    print("🧪 Testing Vocabulary Loading and Translation...")
    print("=" * 50)
    
    try:
        # Initialize database
        db = VocabularyDatabase("brij_vocabulary.db")
        await db.initialize()
        print("✅ Database initialized")
        
        # Create vocabulary loader
        loader = VocabularyLoader(db)
        
        # Load from product.md
        product_md_path = "data/product.md"
        
        if not Path(product_md_path).exists():
            print(f"❌ File not found: {product_md_path}")
            return False
        
        print(f"📖 Loading vocabulary from {product_md_path}...")
        result = await loader.load_from_product_md(product_md_path)
        
        print(f"✅ Vocabulary loaded: {result['terms_loaded']} terms")
        print(f"⚠️  Terms skipped: {result['terms_skipped']}")
        
        if result['errors']:
            print(f"❌ Errors encountered:")
            for error in result['errors'][:5]:  # Show first 5 errors
                print(f"   - {error}")
        
        # Get statistics
        stats = await loader.get_vocabulary_stats()
        print(f"\n📊 Database Statistics:")
        print(f"   - Total Terms: {stats['total_terms']}")
        print(f"   - Verified Terms: {stats['verified_terms']}")
        
        # Test some simple translations
        print(f"\n🔤 Testing Simple Translations:")
        
        # Initialize translation system
        translation_system = TranslationSystem(db)
        
        # Test some basic words
        test_words = ["राधे", "कान्हा", "श्याम", "वृंदावन", "गोकुल"]
        
        for word in test_words:
            try:
                result = await translation_system.translate_brij_to_hindi(word)
                print(f"   - {word} → {result.translated_text} (Hindi)")
                
                result = await translation_system.translate_brij_to_english(word)
                print(f"   - {word} → {result.translated_text} (English)")
                
            except Exception as e:
                print(f"   - {word} → Error: {str(e)}")
        
        await db.close()
        return True
        
    except Exception as e:
        print(f"\n❌ Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)