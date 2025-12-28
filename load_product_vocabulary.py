#!/usr/bin/env python3
"""
Script to load vocabulary from product.md file only.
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
        
        if result.get('categories_found'):
            print(f"📂 Categories found: {', '.join(result['categories_found'])}")
        
        # Get final statistics
        print("\n" + "=" * 50)
        print("📊 Final Vocabulary Statistics:")
        stats = await loader.get_vocabulary_stats()
        
        print(f"📈 Total Terms in Database: {stats['total_terms']}")
        print(f"✅ Verified Terms: {stats['verified_terms']}")
        print(f"⏳ Needs Review: {stats['needs_review']}")
        
        print(f"\n📂 Terms by Category:")
        for category, count in stats['by_category'].items():
            if count > 0:
                print(f"   - {category.title()}: {count} terms")
        
        await db.close()
        
        if result['terms_loaded'] > 0:
            print(f"\n🎉 Successfully loaded {result['terms_loaded']} vocabulary terms from product.md!")
            print("🚀 You can now start the API server with: python3 run_api.py")
            print("🌐 Then visit: http://localhost:8000")
            return True
        else:
            print("\n⚠️  No terms were loaded. Check the errors above.")
            return False
        
    except Exception as e:
        print(f"\n❌ Error during vocabulary loading: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)