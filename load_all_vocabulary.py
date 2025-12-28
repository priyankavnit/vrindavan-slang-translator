#!/usr/bin/env python3
"""
Script to load all vocabulary JSON files into the Brij translator database.
"""

import asyncio
import json
import sys
from pathlib import Path

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent))

from brij_translator.database.vocabulary_db import VocabularyDatabase
from brij_translator.vocabulary.vocabulary_loader import VocabularyLoader


def convert_simple_format_to_full(data):
    """Convert simple format to full vocabulary format."""
    if not isinstance(data, list):
        return {"vocabulary": []}
    
    vocabulary = []
    
    for item in data:
        # Handle the new format with "brij", "hindi", "english", "subtext", "category"
        if "brij" in item and "category" in item:
            # Map categories to system categories
            category_mapping = {
                "greeting": "cultural",
                "belief_expression": "devotional", 
                "daily_belief": "everyday",
                "emotional_reassurance": "devotional",
                "emotional_state": "cultural",
                "place_identity": "tourism",
                "character_trait": "cultural",
                "speech_style": "cultural",
                "behavior_guidance": "tourism",
                "nikunj_context": "tourism",
                "banke_bihari_context": "tourism",
                "radha_raman_context": "tourism",
                "saint_teaching": "devotional",
                "saint_guidance": "devotional",
                "saint_reassurance": "devotional",
                "saint_reflection": "devotional",
                "saint_warning": "devotional",
                "saint_advice": "devotional",
                "general_warning": "tourism"
            }
            
            user_category = item.get("category", "")
            system_category = category_mapping.get(user_category, "cultural")
            
            # Determine subcategory
            subcategory_mapping = {
                "greeting": "greetings",
                "belief_expression": "spiritual_concepts",
                "daily_belief": "daily_expressions", 
                "emotional_reassurance": "spiritual_concepts",
                "emotional_state": "emotional_expressions",
                "place_identity": "place_culture",
                "character_trait": "character_descriptions",
                "speech_style": "communication_style",
                "behavior_guidance": "cultural_guidance",
                "nikunj_context": "sacred_places",
                "banke_bihari_context": "temple_culture",
                "radha_raman_context": "temple_culture",
                "saint_teaching": "spiritual_wisdom",
                "saint_guidance": "spiritual_guidance",
                "saint_reassurance": "spiritual_comfort",
                "saint_reflection": "spiritual_insights",
                "saint_warning": "spiritual_warnings",
                "saint_advice": "spiritual_advice",
                "general_warning": "cultural_warnings"
            }
            
            subcategory = subcategory_mapping.get(user_category, "general")
            
            # Create cultural context
            subtext = item.get("subtext", "")
            cultural_context = {
                "spiritual_significance": f"Brij cultural expression: {subtext}",
                "historical_background": f"Traditional saying in Brij culture expressing {user_category.replace('_', ' ')}",
                "related_concepts": ["Radha", "Krishna", "Braj", "emotion", "culture"],
                "confidence": 0.9
            }
            
            # Generate tags
            tags = [system_category, user_category.replace("_", " ")]
            if "radha" in item.get("brij", "").lower():
                tags.append("radha")
            if "shyam" in item.get("brij", "").lower() or "krishna" in item.get("hindi", "").lower():
                tags.append("krishna")
            if "braj" in item.get("brij", "").lower():
                tags.append("braj")
            
            entry = {
                "brij_term": item.get("brij", ""),
                "hindi_translation": item.get("hindi", ""),
                "english_translation": item.get("english", ""),
                "category": system_category,
                "subcategory": subcategory,
                "cultural_context": cultural_context,
                "tags": tags,
                "contributor": "curated",
                "verified": True,
                "confidence": 0.9,
                "needs_review": False
            }
            
            vocabulary.append(entry)
    
    return {"vocabulary": vocabulary}


async def load_vocabulary_file(loader, file_path, file_description):
    """Load vocabulary from a single file."""
    print(f"📖 Loading {file_description} from {file_path}...")
    
    try:
        if not Path(file_path).exists():
            print(f"⚠️  File not found: {file_path}")
            return {"terms_loaded": 0, "terms_skipped": 0, "errors": [f"File not found: {file_path}"]}
        
        # Read the file
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Check if it's already in full format or needs conversion
        if isinstance(data, dict) and "vocabulary" in data:
            # Already in full format
            result = await loader.load_from_json(file_path)
        else:
            # Convert simple format to full format
            full_data = convert_simple_format_to_full(data)
            
            # Save converted data to temporary file
            temp_file = f"temp_{Path(file_path).name}"
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(full_data, f, ensure_ascii=False, indent=2)
            
            # Load from temporary file
            result = await loader.load_from_json(temp_file)
            
            # Clean up temporary file
            Path(temp_file).unlink()
        
        print(f"✅ {file_description}: {result['terms_loaded']} terms loaded, {result['terms_skipped']} skipped")
        
        if result['errors']:
            print(f"⚠️  Errors in {file_description}:")
            for error in result['errors'][:3]:  # Show first 3 errors
                print(f"   - {error}")
        
        return result
        
    except Exception as e:
        error_msg = f"Error loading {file_description}: {str(e)}"
        print(f"❌ {error_msg}")
        return {"terms_loaded": 0, "terms_skipped": 0, "errors": [error_msg]}


async def main():
    """Load all vocabulary files."""
    print("🚀 Loading All Brij Vocabulary Data...")
    print("=" * 50)
    
    try:
        # Initialize database
        db = VocabularyDatabase("brij_vocabulary.db")
        await db.initialize()
        print("✅ Database initialized")
        
        # Create vocabulary loader
        loader = VocabularyLoader(db)
        
        # List of vocabulary files to load
        vocabulary_files = [
            ("vocabulary_devotional.json", "Devotional Terms"),
            ("vocabulary_places.json", "Places and Tourism"),
            ("vocabulary_everyday.json", "Everyday Vocabulary"),
            ("brij_conversational_phrases.json", "Conversational Phrases"),
            ("brij_radha_expressions.json", "Radha Expressions"),
            ("brij_vrindavan_guidance.json", "Vrindavan Guidance"),
            ("brij_saint_teachings.json", "Saint Teachings"),
            ("brij_saint_warnings.json", "Saint Warnings"),
            ("brij_general_warnings.json", "General Warnings"),
            ("sample_vocabulary.json", "Sample Vocabulary"),
        ]
        
        total_loaded = 0
        total_skipped = 0
        all_errors = []
        
        # Load each file
        for file_path, description in vocabulary_files:
            result = await load_vocabulary_file(loader, file_path, description)
            total_loaded += result["terms_loaded"]
            total_skipped += result["terms_skipped"]
            all_errors.extend(result["errors"])
        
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
        
        print(f"\n📋 Loading Summary:")
        print(f"   - Terms Loaded: {total_loaded}")
        print(f"   - Terms Skipped: {total_skipped}")
        print(f"   - Total Errors: {len(all_errors)}")
        
        if all_errors and len(all_errors) <= 10:
            print(f"\n⚠️  Errors encountered:")
            for error in all_errors:
                print(f"   - {error}")
        
        await db.close()
        
        if total_loaded > 0:
            print(f"\n🎉 Successfully loaded {total_loaded} vocabulary terms!")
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