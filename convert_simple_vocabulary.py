#!/usr/bin/env python3
"""
Convert simple vocabulary format to full JSON format for the Brij translator.
"""

import json
import sys
from pathlib import Path
from typing import List, Dict, Any


def convert_simple_to_full_format(simple_data: List[Dict[str, str]]) -> Dict[str, Any]:
    """Convert simple vocabulary format to full format.
    
    Supports multiple input formats:
    1. Simple word: {"brij_word": "maiya", "plain_hindi": "maa", "english": "mother", "usage_context": "affectionate", "notes": "..."}
    2. Phrase: {"brij_phrase": "kal dekhenge", "plain_hindi": "shayad kal", "english": "maybe tomorrow", "subtext": "soft delay", "tone": "gentle", "scenario": "daily conversation"}
    3. Place expression: {"place": "Nidhivan", "brij_phrase": "raat ki baat nahi karte", "plain_hindi": "is par charcha nahi hoti", "english": "people avoid discussing it", "reason": "respect and privacy"}
    4. Devotional line: {"brij_line": "yamuna maiya paavan karo", "plain_hindi": "yamuna maa humein pavitra karo", "english": "mother Yamuna, purify us", "used_when": "morning river visit", "emotion": "gratitude"}
    """
    
    vocabulary = []
    
    for item in simple_data:
        # Detect format type and extract fields
        entry_type, brij_term, hindi_translation, english_translation, context_info = detect_format_and_extract(item)
        
        if not brij_term or not hindi_translation or not english_translation:
            print(f"Skipping incomplete entry: {item}")
            continue
        
        # Determine category and subcategory based on entry type and context
        category = determine_category_by_type(entry_type, context_info)
        subcategory = determine_subcategory_by_type(entry_type, context_info, english_translation)
        
        # Create cultural context based on entry type
        cultural_context = create_cultural_context_by_type(entry_type, context_info)
        
        # Generate tags based on entry type and context
        tags = generate_tags_by_type(entry_type, context_info, category)
        
        # Create full vocabulary entry
        entry = {
            "brij_term": brij_term,
            "hindi_translation": hindi_translation,
            "english_translation": english_translation,
            "category": category,
            "subcategory": subcategory,
            "cultural_context": cultural_context,
            "tags": tags,
            "contributor": "user",
            "verified": False,
            "confidence": 0.8,
            "needs_review": True
        }
        
        vocabulary.append(entry)
    
    return {"vocabulary": vocabulary}


def detect_format_and_extract(item: Dict[str, str]) -> tuple:
    """Detect the format type and extract relevant fields.
    
    Returns: (entry_type, brij_term, hindi_translation, english_translation, context_info)
    """
    
    # Format 5: New structured format with brij/hindi/english/subtext/category
    if "brij" in item and "hindi" in item and "english" in item:
        return (
            "structured_phrase",
            item.get("brij", ""),
            item.get("hindi", ""),
            item.get("english", ""),
            {
                "subtext": item.get("subtext", ""),
                "category": item.get("category", ""),
                "original_category": item.get("category", "")
            }
        )
    
    # Format 1: Simple word
    elif "brij_word" in item:
        return (
            "word",
            item.get("brij_word", ""),
            item.get("plain_hindi", ""),
            item.get("english", ""),
            {
                "usage_context": item.get("usage_context", ""),
                "notes": item.get("notes", "")
            }
        )
    
    # Format 2: Phrase
    elif "brij_phrase" in item and "place" not in item:
        return (
            "phrase",
            item.get("brij_phrase", ""),
            item.get("plain_hindi", ""),
            item.get("english", ""),
            {
                "subtext": item.get("subtext", ""),
                "tone": item.get("tone", ""),
                "scenario": item.get("scenario", "")
            }
        )
    
    # Format 3: Place expression
    elif "place" in item and "brij_phrase" in item:
        return (
            "place_expression",
            item.get("brij_phrase", ""),
            item.get("plain_hindi", ""),
            item.get("english", ""),
            {
                "place": item.get("place", ""),
                "reason": item.get("reason", "")
            }
        )
    
    # Format 4: Devotional line
    elif "brij_line" in item:
        return (
            "devotional_line",
            item.get("brij_line", ""),
            item.get("plain_hindi", ""),
            item.get("english", ""),
            {
                "used_when": item.get("used_when", ""),
                "emotion": item.get("emotion", "")
            }
        )
    
    # Fallback: treat as simple word
    else:
        return (
            "word",
            item.get("brij_word", item.get("brij_phrase", item.get("brij_line", item.get("brij", "")))),
            item.get("plain_hindi", item.get("hindi", "")),
            item.get("english", ""),
            {"notes": str(item)}
        )


def determine_category_by_type(entry_type: str, context_info: Dict[str, str]) -> str:
    """Determine category based on entry type and context."""
    
    if entry_type == "structured_phrase":
        original_category = context_info.get("original_category", "").lower()
        
        # Map original categories to our system categories
        category_mapping = {
            "daily_speech": "everyday",
            "movement_time": "everyday", 
            "shop_talk": "cultural",
            "social_courtesy": "cultural",
            "home_family": "everyday",
            "children_elders": "cultural",
            "emotional_state": "cultural"
        }
        
        return category_mapping.get(original_category, "everyday")
    
    elif entry_type == "devotional_line":
        return "devotional"
    
    elif entry_type == "place_expression":
        return "tourism"
    
    elif entry_type == "phrase":
        scenario = context_info.get("scenario", "").lower()
        tone = context_info.get("tone", "").lower()
        
        if "daily" in scenario or "conversation" in scenario:
            return "everyday"
        elif "formal" in tone or "respectful" in tone:
            return "cultural"
        else:
            return "everyday"
    
    elif entry_type == "word":
        usage_context = context_info.get("usage_context", "").lower()
        notes = context_info.get("notes", "").lower()
        
        if any(word in usage_context + notes for word in ["devotional", "spiritual", "prayer"]):
            return "devotional"
        elif any(word in usage_context + notes for word in ["festival", "celebration"]):
            return "seasonal"
        elif any(word in usage_context + notes for word in ["temple", "pilgrimage", "place"]):
            return "tourism"
        else:
            return "everyday"
    
    return "cultural"


def determine_subcategory_by_type(entry_type: str, context_info: Dict[str, str], english: str) -> str:
    """Determine subcategory based on entry type and context."""
    
    if entry_type == "structured_phrase":
        original_category = context_info.get("original_category", "").lower()
        
        # Map original categories to subcategories
        subcategory_mapping = {
            "daily_speech": "conversational_phrases",
            "movement_time": "time_and_movement",
            "shop_talk": "commerce_and_trade",
            "social_courtesy": "social_etiquette",
            "home_family": "family_and_home",
            "children_elders": "generational_relations",
            "emotional_state": "emotions_and_feelings"
        }
        
        return subcategory_mapping.get(original_category, "general_phrases")
    
    elif entry_type == "devotional_line":
        return "prayers_and_chants"
    
    elif entry_type == "place_expression":
        return "place_customs"
    
    elif entry_type == "phrase":
        scenario = context_info.get("scenario", "").lower()
        subtext = context_info.get("subtext", "").lower()
        
        if "conversation" in scenario:
            return "conversational_phrases"
        elif "delay" in subtext or "refusal" in subtext:
            return "polite_expressions"
        else:
            return "common_phrases"
    
    elif entry_type == "word":
        # Use existing logic for words
        return determine_subcategory(
            context_info.get("usage_context", ""),
            context_info.get("notes", ""),
            english
        )
    
    return "general"


def create_cultural_context_by_type(entry_type: str, context_info: Dict[str, str]) -> Dict[str, Any]:
    """Create cultural context based on entry type."""
    
    if entry_type == "structured_phrase":
        subtext = context_info.get("subtext", "")
        original_category = context_info.get("original_category", "")
        
        # Create meaningful cultural context based on subtext
        spiritual_significance = f"Brij conversational expression with subtext: {subtext}"
        historical_background = f"Traditional phrase used in {original_category.replace('_', ' ')} contexts in Brij culture"
        
        # Extract related concepts from subtext and category
        related_concepts = []
        if "polite" in subtext.lower():
            related_concepts.extend(["politeness", "courtesy", "social_harmony"])
        if "reassurance" in subtext.lower():
            related_concepts.extend(["reassurance", "comfort", "support"])
        if "avoidance" in subtext.lower():
            related_concepts.extend(["diplomacy", "indirect_communication"])
        if "humility" in subtext.lower():
            related_concepts.extend(["humility", "modesty", "respect"])
        if "surrender" in subtext.lower():
            related_concepts.extend(["surrender", "faith", "acceptance"])
        
        # Add category-specific concepts
        if "daily_speech" in original_category:
            related_concepts.extend(["daily_conversation", "informal_speech"])
        elif "social_courtesy" in original_category:
            related_concepts.extend(["social_etiquette", "respect", "hierarchy"])
        elif "emotional_state" in original_category:
            related_concepts.extend(["emotions", "feelings", "inner_state"])
        
        return {
            "spiritual_significance": spiritual_significance,
            "historical_background": historical_background,
            "related_concepts": list(set(related_concepts)),
            "confidence": 0.85
        }
    
    elif entry_type == "devotional_line":
        used_when = context_info.get("used_when", "")
        emotion = context_info.get("emotion", "")
        
        return {
            "spiritual_significance": f"Devotional expression used {used_when}, expressing {emotion}",
            "historical_background": "Traditional prayer or chant in Brij devotional practice",
            "related_concepts": ["devotion", "prayer", emotion, "Yamuna"] if "yamuna" in context_info.get("used_when", "").lower() else ["devotion", "prayer", emotion],
            "confidence": 0.9
        }
    
    elif entry_type == "place_expression":
        place = context_info.get("place", "")
        reason = context_info.get("reason", "")
        
        return {
            "spiritual_significance": f"Expression related to {place}, reflecting {reason}",
            "historical_background": f"Traditional saying associated with {place} in Vrindavan",
            "related_concepts": [place.lower(), "tradition", "respect", "sacred_places"],
            "confidence": 0.85
        }
    
    elif entry_type == "phrase":
        subtext = context_info.get("subtext", "")
        tone = context_info.get("tone", "")
        scenario = context_info.get("scenario", "")
        
        return {
            "spiritual_significance": f"Conversational phrase with {tone} tone, used for {subtext}",
            "historical_background": f"Common expression in {scenario} in Brij culture",
            "related_concepts": ["conversation", tone, "politeness"] if "polite" in subtext else ["conversation", tone],
            "confidence": 0.8
        }
    
    elif entry_type == "word":
        # Use existing logic for words
        usage_context = context_info.get("usage_context", "")
        notes = context_info.get("notes", "")
        
        return {
            "spiritual_significance": extract_spiritual_significance(usage_context, notes),
            "historical_background": extract_historical_background(usage_context, notes),
            "related_concepts": extract_related_concepts(usage_context, notes),
            "confidence": 0.8
        }
    
    return {"confidence": 0.7}


def generate_tags_by_type(entry_type: str, context_info: Dict[str, str], category: str) -> List[str]:
    """Generate tags based on entry type and context."""
    
    tags = [category]
    
    if entry_type == "structured_phrase":
        original_category = context_info.get("original_category", "")
        subtext = context_info.get("subtext", "").lower()
        
        # Add category-specific tags
        tags.append("phrase")
        tags.append(original_category)
        
        # Add subtext-based tags
        if "polite" in subtext:
            tags.extend(["polite", "courteous"])
        if "reassurance" in subtext:
            tags.extend(["reassuring", "supportive"])
        if "avoidance" in subtext:
            tags.extend(["diplomatic", "indirect"])
        if "delay" in subtext:
            tags.extend(["postponement", "flexible"])
        if "humility" in subtext:
            tags.extend(["humble", "modest"])
        if "surrender" in subtext:
            tags.extend(["surrender", "faith"])
        if "commitment" in subtext:
            tags.append("non_committal")
        if "trust" in subtext:
            tags.append("trust_based")
        
        # Add specific contextual tags
        if "daily_speech" in original_category:
            tags.extend(["conversational", "informal"])
        elif "shop_talk" in original_category:
            tags.extend(["commerce", "business", "market"])
        elif "social_courtesy" in original_category:
            tags.extend(["social", "respectful", "etiquette"])
        elif "emotional_state" in original_category:
            tags.extend(["emotional", "feelings", "inner_state"])
    
    elif entry_type == "devotional_line":
        tags.extend(["devotional", "prayer", "chant"])
        emotion = context_info.get("emotion", "")
        if emotion:
            tags.append(emotion)
        if "yamuna" in context_info.get("used_when", "").lower():
            tags.append("yamuna")
    
    elif entry_type == "place_expression":
        place = context_info.get("place", "").lower()
        tags.extend(["place", "tradition", "custom"])
        if place:
            tags.append(place)
        if "respect" in context_info.get("reason", "").lower():
            tags.append("respectful")
    
    elif entry_type == "phrase":
        tone = context_info.get("tone", "")
        scenario = context_info.get("scenario", "")
        subtext = context_info.get("subtext", "")
        
        tags.extend(["phrase", "conversational"])
        if tone:
            tags.append(tone)
        if "polite" in subtext:
            tags.append("polite")
        if "daily" in scenario:
            tags.append("daily")
    
    elif entry_type == "word":
        # Use existing logic for words
        usage_context = context_info.get("usage_context", "")
        notes = context_info.get("notes", "")
        tags.extend(generate_tags(usage_context, notes, category))
    
    return list(set(tags))  # Remove duplicates
    """Determine category from usage context and notes."""
    context_lower = (usage_context + " " + notes).lower()
    
    if any(word in context_lower for word in ["devotional", "spiritual", "prayer", "worship", "divine"]):
        return "devotional"
    elif any(word in context_lower for word in ["festival", "celebration", "holi", "janmashtami"]):
        return "seasonal"
    elif any(word in context_lower for word in ["temple", "pilgrimage", "place", "location", "visit"]):
        return "tourism"
    elif any(word in context_lower for word in ["ceremony", "ritual", "formal"]):
        return "ceremonial"
    elif any(word in context_lower for word in ["everyday", "daily", "common", "family", "affectionate"]):
        return "everyday"
    else:
        return "cultural"


def determine_subcategory(usage_context: str, notes: str, english: str) -> str:
    """Determine subcategory from context and meaning."""
    context_lower = (usage_context + " " + notes + " " + english).lower()
    
    # Family relations
    if any(word in context_lower for word in ["mother", "father", "sister", "brother", "family", "elder"]):
        return "family_relations"
    
    # Places
    if any(word in context_lower for word in ["place", "location", "temple", "village", "city"]):
        return "places"
    
    # Food
    if any(word in context_lower for word in ["food", "sweet", "eat", "drink", "milk", "butter"]):
        return "food"
    
    # People
    if any(word in context_lower for word in ["person", "people", "boy", "girl", "friend"]):
        return "people"
    
    # Spiritual concepts
    if any(word in context_lower for word in ["devotion", "prayer", "worship", "spiritual", "divine"]):
        return "spiritual_concepts"
    
    # Default
    return "general"


def extract_spiritual_significance(usage_context: str, notes: str) -> str:
    """Extract spiritual significance from context and notes."""
    context_lower = (usage_context + " " + notes).lower()
    
    if "devotional" in context_lower:
        return f"Used in devotional context. {notes}"
    elif "spiritual" in context_lower:
        return f"Has spiritual significance. {notes}"
    elif "affectionate" in context_lower:
        return f"Expresses affection and reverence. {notes}"
    else:
        return notes if notes else "Traditional Brij expression"


def extract_historical_background(usage_context: str, notes: str) -> str:
    """Extract historical background from context and notes."""
    if "yamuna" in notes.lower():
        return "Associated with river Yamuna, sacred in Krishna tradition"
    elif "elder" in notes.lower():
        return "Traditional respectful term for elders in Brij culture"
    elif "krishna" in (usage_context + notes).lower():
        return "Connected to Krishna traditions and stories"
    else:
        return "Traditional expression in Brij language and culture"


def extract_related_concepts(usage_context: str, notes: str) -> List[str]:
    """Extract related concepts from context and notes."""
    concepts = []
    text = (usage_context + " " + notes).lower()
    
    if "yamuna" in text:
        concepts.extend(["Yamuna", "river", "sacred"])
    if "krishna" in text:
        concepts.extend(["Krishna", "devotion"])
    if "mother" in text:
        concepts.extend(["mother", "family", "respect"])
    if "elder" in text:
        concepts.extend(["respect", "tradition", "family"])
    if "affectionate" in text:
        concepts.extend(["love", "affection", "endearment"])
    if "devotional" in text:
        concepts.extend(["devotion", "spiritual", "reverence"])
    
    return list(set(concepts))  # Remove duplicates


def generate_tags(usage_context: str, notes: str, category: str) -> List[str]:
    """Generate tags from usage context, notes, and category."""
    tags = [category]
    text = (usage_context + " " + notes).lower()
    
    if "affectionate" in text:
        tags.append("affectionate")
    if "devotional" in text:
        tags.append("devotional")
    if "formal" in text:
        tags.append("formal")
    if "casual" in text:
        tags.append("casual")
    if "respectful" in text:
        tags.append("respectful")
    if "yamuna" in text:
        tags.append("yamuna")
    if "elder" in text:
        tags.append("elder")
    if "family" in text:
        tags.append("family")
    
    return list(set(tags))  # Remove duplicates


def main():
    """Main function to convert vocabulary."""
    if len(sys.argv) != 3:
        print("Usage: python3 convert_simple_vocabulary.py <input_file.json> <output_file.json>")
        print("\nInput format should be a JSON array of objects with:")
        print('  - "brij_word": "word in Brij"')
        print('  - "plain_hindi": "Hindi translation"') 
        print('  - "english": "English translation"')
        print('  - "usage_context": "context description"')
        print('  - "notes": "additional notes"')
        print("\nExample:")
        print('  {"brij_word": "maiya", "plain_hindi": "maa", "english": "mother", "usage_context": "affectionate, devotional", "notes": "used for Yamuna or elders"}')
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    try:
        # Read input file
        with open(input_file, 'r', encoding='utf-8') as f:
            simple_data = json.load(f)
        
        # Handle both array format and single object format
        if isinstance(simple_data, dict):
            simple_data = [simple_data]
        
        print(f"Converting {len(simple_data)} vocabulary entries...")
        
        # Convert to full format
        full_data = convert_simple_to_full_format(simple_data)
        
        # Write output file
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(full_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Converted {len(full_data['vocabulary'])} entries")
        print(f"📁 Output saved to: {output_file}")
        print(f"🚀 You can now upload {output_file} to the translator API")
        
    except FileNotFoundError:
        print(f"❌ Input file not found: {input_file}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in input file: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error converting vocabulary: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()