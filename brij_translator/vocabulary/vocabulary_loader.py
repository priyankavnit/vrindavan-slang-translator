"""Vocabulary loader for parsing context files and loading vocabulary data."""

import re
import json
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime
from uuid import uuid4

from ..models.vocabulary import VocabularyEntry
from ..models.base import VocabularyCategory
from ..models.translation import CulturalContext
from ..database.vocabulary_db import VocabularyDatabase


class VocabularyLoader:
    """Loads vocabulary from various sources into the database."""
    
    def __init__(self, database: VocabularyDatabase):
        """Initialize the vocabulary loader.
        
        Args:
            database: The vocabulary database instance
        """
        self.database = database
    
    async def load_from_product_md(self, file_path: str) -> Dict[str, Any]:
        """Load vocabulary from product.md file.
        
        Args:
            file_path: Path to the product.md file
            
        Returns:
            Dictionary with loading results
        """
        result = {
            "terms_loaded": 0,
            "terms_skipped": 0,
            "errors": [],
            "categories_found": []
        }
        
        try:
            if not Path(file_path).exists():
                result["errors"].append(f"File not found: {file_path}")
                return result
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse the markdown content
            entries = self._parse_product_md(content)
            
            # Load entries into database
            for entry in entries:
                try:
                    await self.database.add_term(entry)
                    result["terms_loaded"] += 1
                    
                    if entry.category.value not in result["categories_found"]:
                        result["categories_found"].append(entry.category.value)
                        
                except Exception as e:
                    result["terms_skipped"] += 1
                    result["errors"].append(f"Failed to load term '{entry.brij_term}': {str(e)}")
            
        except Exception as e:
            result["errors"].append(f"Error reading file: {str(e)}")
        
        return result
    
    def _parse_product_md(self, content: str) -> List[VocabularyEntry]:
        """Parse product.md content and extract vocabulary entries.
        
        Args:
            content: The markdown content
            
        Returns:
            List of VocabularyEntry objects
        """
        entries = []
        
        # Split content into sections
        sections = re.split(r'^## (.+)$', content, flags=re.MULTILINE)
        
        current_category = VocabularyCategory.CULTURAL
        current_subcategory = "general"
        
        for i in range(1, len(sections), 2):
            section_title = sections[i].strip()
            section_content = sections[i + 1] if i + 1 < len(sections) else ""
            
            # Determine category from section title
            category, subcategory = self._determine_category(section_title)
            current_category = category
            current_subcategory = subcategory
            
            # Extract individual terms from section
            term_entries = self._extract_terms_from_section(section_content, current_category, current_subcategory)
            entries.extend(term_entries)
            
            # Also extract conversational phrases if present
            phrase_entries = self._extract_phrases_from_section(section_content, current_category, current_subcategory)
            entries.extend(phrase_entries)
        
        return entries
    
    def _determine_category(self, section_title: str) -> tuple:
        """Determine category and subcategory from section title.
        
        Args:
            section_title: The section title
            
        Returns:
            Tuple of (category, subcategory)
        """
        title_lower = section_title.lower()
        
        if any(word in title_lower for word in ["devotional", "spiritual", "saint", "radha expressions"]):
            return VocabularyCategory.DEVOTIONAL, "spiritual_terms"
        elif any(word in title_lower for word in ["festival", "celebration"]):
            return VocabularyCategory.SEASONAL, "festivals"
        elif any(word in title_lower for word in ["everyday", "daily", "food", "family", "behavioral"]):
            return VocabularyCategory.EVERYDAY, "daily_life"
        elif any(word in title_lower for word in ["tourism", "places", "geography", "temple", "vrindavan", "sacred places"]):
            return VocabularyCategory.TOURISM, "places_and_sites"
        elif any(word in title_lower for word in ["conversational", "expressions", "greetings", "phrases"]):
            return VocabularyCategory.CULTURAL, "conversational"
        elif any(word in title_lower for word in ["warning", "guidance", "cultural context"]):
            return VocabularyCategory.CULTURAL, "guidance"
        else:
            return VocabularyCategory.CULTURAL, "general"
    
    def _extract_terms_from_section(self, content: str, category: VocabularyCategory, subcategory: str) -> List[VocabularyEntry]:
        """Extract vocabulary terms from a section.
        
        Args:
            content: Section content
            category: Vocabulary category
            subcategory: Vocabulary subcategory
            
        Returns:
            List of VocabularyEntry objects
        """
        entries = []
        
        # Pattern to match term definitions
        # Looks for: ### term_name followed by various fields
        term_pattern = r'### (.+?)\n(.*?)(?=\n### |\n## |\Z)'
        
        matches = re.findall(term_pattern, content, re.DOTALL)
        
        for brij_term, term_content in matches:
            brij_term = brij_term.strip()
            
            # Extract fields from term content
            hindi_translation = self._extract_field(term_content, "Hindi Translation")
            english_translation = self._extract_field(term_content, "English Translation")
            cultural_context_text = self._extract_field(term_content, "Cultural Context")
            usage = self._extract_field(term_content, "Usage")
            spiritual_significance = self._extract_field(term_content, "Spiritual Significance")
            historical_significance = self._extract_field(term_content, "Historical Significance")
            regional_significance = self._extract_field(term_content, "Regional Significance")
            tourism_note = self._extract_field(term_content, "Tourism Note")
            pilgrimage_significance = self._extract_field(term_content, "Pilgrimage Significance")
            
            # Skip if essential fields are missing
            if not hindi_translation or not english_translation:
                continue
            
            # Build cultural context
            cultural_context = CulturalContext(
                spiritual_significance=spiritual_significance,
                historical_background=historical_significance or regional_significance,
                cultural_references=[],
                appropriate_usage=[],  # Empty list instead of strings
                related_concepts=[],
                source_file="product.md",
                confidence=0.9  # High confidence for curated content
            )
            
            # Determine tags based on content
            tags = self._determine_tags(category, term_content)
            
            # Create vocabulary entry
            entry = VocabularyEntry(
                id=str(uuid4()),
                brij_term=brij_term,
                hindi_translation=hindi_translation,
                english_translation=english_translation,
                category=category,
                subcategory=subcategory,
                pronunciation=None,  # Could be added later
                cultural_context=cultural_context,
                examples=[],  # Could be extracted from usage field
                tags=tags,
                contributor="system",
                verified=True,  # Curated content is verified
                source_file="product.md",
                confidence=0.9,
                needs_review=False,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            
            entries.append(entry)
        
        return entries
    
    def _extract_field(self, content: str, field_name: str) -> Optional[str]:
        """Extract a specific field from term content.
        
        Args:
            content: Term content
            field_name: Field name to extract
            
        Returns:
            Field value or None if not found
        """
        pattern = rf'\*\*{re.escape(field_name)}:\*\*\s*(.+?)(?=\n\*\*|\n\n|\Z)'
        match = re.search(pattern, content, re.DOTALL)
        
        if match:
            return match.group(1).strip()
        return None
    
    def _determine_tags(self, category: VocabularyCategory, content: str) -> List[str]:
        """Determine tags based on category and content.
        
        Args:
            category: Vocabulary category
            content: Term content
            
        Returns:
            List of tags
        """
        tags = []
        
        # Category-based tags
        if category == VocabularyCategory.DEVOTIONAL:
            tags.extend(["devotional", "spiritual", "formal"])
        elif category == VocabularyCategory.EVERYDAY:
            tags.extend(["everyday", "casual"])
        elif category == VocabularyCategory.SEASONAL:
            tags.extend(["festival", "celebration", "seasonal"])
        elif category == VocabularyCategory.TOURISM:
            tags.extend(["tourism", "pilgrimage", "places"])
        
        # Content-based tags
        content_lower = content.lower()
        
        if "krishna" in content_lower or "कृष्ण" in content_lower:
            tags.append("krishna")
        if "radha" in content_lower or "राधा" in content_lower:
            tags.append("radha")
        if "temple" in content_lower or "मंदिर" in content_lower:
            tags.append("temple")
        if "festival" in content_lower or "त्योहार" in content_lower:
            tags.append("festival")
        if "sacred" in content_lower or "पवित्र" in content_lower:
            tags.append("sacred")
        if "pilgrimage" in content_lower or "तीर्थ" in content_lower:
            tags.append("pilgrimage")
        
        return list(set(tags))  # Remove duplicates
    
    def _extract_phrases_from_section(self, content: str, category: VocabularyCategory, subcategory: str) -> List[VocabularyEntry]:
        """Extract conversational phrases from sections with phrase format.
        
        Args:
            content: Section content
            category: Vocabulary category
            subcategory: Vocabulary subcategory
            
        Returns:
            List of VocabularyEntry objects
        """
        entries = []
        
        # Pattern to match phrase definitions like:
        # ### "phrase"
        # **Hindi:** translation
        # **English:** translation
        # **Subtext:** meaning
        # **Category:** category
        phrase_pattern = r'### "(.+?)"\n\*\*Hindi:\*\*\s*(.+?)\n\*\*English:\*\*\s*(.+?)\n\*\*Subtext:\*\*\s*(.+?)(?:\n\*\*Category:\*\*\s*(.+?))?(?=\n### |\n## |\Z)'
        
        matches = re.findall(phrase_pattern, content, re.DOTALL)
        
        for brij_phrase, hindi_trans, english_trans, subtext, phrase_category in matches:
            brij_phrase = brij_phrase.strip()
            hindi_trans = hindi_trans.strip()
            english_trans = english_trans.strip()
            subtext = subtext.strip()
            phrase_category = phrase_category.strip() if phrase_category else ""
            
            # Build cultural context with subtext
            cultural_context = CulturalContext(
                spiritual_significance=f"Brij cultural expression: {subtext}",
                historical_background=f"Traditional phrase in Brij culture expressing {phrase_category.replace('_', ' ')}",
                cultural_references=[],
                appropriate_usage=[],  # Empty list instead of strings
                related_concepts=["Radha", "Krishna", "Braj", "emotion", "culture"],
                source_file="product.md",
                confidence=0.9
            )
            
            # Determine tags
            tags = [category.value, "conversational", "phrase"]
            if "radha" in brij_phrase.lower():
                tags.append("radha")
            if "shyam" in brij_phrase.lower() or "krishna" in hindi_trans.lower():
                tags.append("krishna")
            if "braj" in brij_phrase.lower():
                tags.append("braj")
            
            # Create vocabulary entry
            entry = VocabularyEntry(
                id=str(uuid4()),
                brij_term=brij_phrase,
                hindi_translation=hindi_trans,
                english_translation=english_trans,
                category=category,
                subcategory=subcategory,
                pronunciation=None,
                cultural_context=cultural_context,
                examples=[],
                tags=tags,
                contributor="system",
                verified=True,
                source_file="product.md",
                confidence=0.9,
                needs_review=False,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            
            entries.append(entry)
        
        return entries
    
    async def load_from_json(self, file_path: str) -> Dict[str, Any]:
        """Load vocabulary from JSON file.
        
        Args:
            file_path: Path to the JSON file
            
        Returns:
            Dictionary with loading results
        """
        result = {
            "terms_loaded": 0,
            "terms_skipped": 0,
            "errors": []
        }
        
        try:
            if not Path(file_path).exists():
                result["errors"].append(f"File not found: {file_path}")
                return result
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Expect format: {"vocabulary": [{"brij_term": "...", "hindi_translation": "...", ...}]}
            vocabulary_list = data.get("vocabulary", [])
            
            for item in vocabulary_list:
                try:
                    entry = self._create_entry_from_dict(item)
                    await self.database.add_term(entry)
                    result["terms_loaded"] += 1
                except Exception as e:
                    result["terms_skipped"] += 1
                    result["errors"].append(f"Failed to load term: {str(e)}")
            
        except Exception as e:
            result["errors"].append(f"Error reading JSON file: {str(e)}")
        
        return result
    
    def _create_entry_from_dict(self, data: Dict[str, Any]) -> VocabularyEntry:
        """Create VocabularyEntry from dictionary data.
        
        Args:
            data: Dictionary with vocabulary data
            
        Returns:
            VocabularyEntry object
        """
        # Required fields
        brij_term = data["brij_term"]
        hindi_translation = data["hindi_translation"]
        english_translation = data["english_translation"]
        
        # Optional fields with defaults
        category_str = data.get("category", "cultural")
        category = VocabularyCategory(category_str)
        subcategory = data.get("subcategory", "general")
        
        # Cultural context
        cultural_context = None
        if "cultural_context" in data:
            ctx_data = data["cultural_context"]
            cultural_context = CulturalContext(
                spiritual_significance=ctx_data.get("spiritual_significance"),
                historical_background=ctx_data.get("historical_background"),
                cultural_references=[],
                appropriate_usage=[],
                related_concepts=ctx_data.get("related_concepts", []),
                source_file=data.get("source_file", "uploaded"),
                confidence=ctx_data.get("confidence", 0.7)
            )
        
        return VocabularyEntry(
            id=str(uuid4()),
            brij_term=brij_term,
            hindi_translation=hindi_translation,
            english_translation=english_translation,
            category=category,
            subcategory=subcategory,
            pronunciation=None,
            cultural_context=cultural_context,
            examples=[],
            tags=data.get("tags", []),
            contributor=data.get("contributor", "user"),
            verified=data.get("verified", False),
            source_file=data.get("source_file", "uploaded"),
            confidence=data.get("confidence", 0.7),
            needs_review=data.get("needs_review", True),
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
    
    async def get_vocabulary_stats(self) -> Dict[str, Any]:
        """Get statistics about the vocabulary database.
        
        Returns:
            Dictionary with vocabulary statistics
        """
        stats = {
            "total_terms": 0,
            "by_category": {},
            "verified_terms": 0,
            "needs_review": 0
        }
        
        try:
            # Get terms by category
            for category in VocabularyCategory:
                terms = await self.database.get_terms_by_category(category)
                count = len(terms)
                stats["by_category"][category.value] = count
                stats["total_terms"] += count
                
                # Count verified and needs review
                for term in terms:
                    if term.verified:
                        stats["verified_terms"] += 1
                    if term.needs_review:
                        stats["needs_review"] += 1
        
        except Exception as e:
            stats["error"] = str(e)
        
        return stats