#!/usr/bin/env python3
"""
Script to load vocabulary from product.md into the database.
"""

import asyncio
import sys
from pathlib import Path

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent))

from brij_translator.database.vocabulary_db import VocabularyDatabase
from brij_translator.vocabulary.vocabulary_loader import VocabularyLoader


async def main():
    """Load vocabulary from product.md file."""
    print("🚀 Loading Brij Vocabulary from product.md...")
    
    try:
        # Initialize database
        db = VocabularyDatabase("brij_vocabulary.db")
        await db.initialize()
        print("✅ Database initialized")
        
        # Create vocabulary loader
        loader = VocabularyLoader(db)
        
        # Check if product.md exists
        product_md_path = Path("data/product.md")
        if not product_md_path.exists():
            print("❌ product.md file not found in data/ directory")
            return False
        
        # Load vocabulary
        print("📖 Loading vocabulary from product.md...")
        result = await loader.load_from_product_md(str(product_md_path))
        
        # Display results
        print(f"\n📊 Loading Results:")
        print(f"✅ Terms Loaded: {result['terms_loaded']}")
        print(f"⚠️  Terms Skipped: {result['terms_skipped']}")
        
        if result['categories_found']:
            print(f"📂 Categories Found: {', '.join(result['categories_found'])}")
        
        if result['errors']:
            print(f"\n❌ Errors:")
            for error in result['errors']:
                print(f"   - {error}")
        
        # Get final stats
        print("\n📈 Final Vocabulary Statistics:")
        stats = await loader.get_vocabulary_stats()
        print(f"   Total Terms: {stats['total_terms']}")
        print(f"   Verified Terms: {stats['verified_terms']}")
        print(f"   By Category:")
        for category, count in stats['by_category'].items():
            if count > 0:
                print(f"     - {category}: {count} terms")
        
        await db.close()
        
        if result['terms_loaded'] > 0:
            print(f"\n🎉 Successfully loaded {result['terms_loaded']} vocabulary terms!")
            print("🚀 You can now start the API server with: python3 run_api.py")
            return True
        else:
            print("\n⚠️  No terms were loaded. Check the errors above.")
            return False
        
    except Exception as e:
        print(f"\n❌ Error loading vocabulary: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)