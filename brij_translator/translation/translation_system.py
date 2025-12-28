"""Core translation system implementation."""

import asyncio
from typing import List, Optional, Dict, Any
from datetime import datetime

from ..core.interfaces import TranslationSystemInterface, VocabularyDatabaseInterface
from ..models.translation import (
    TranslationResult, BrijTranslationResult, LanguageDetection,
    Translation, AlternativeTranslation, PronunciationGuide,
    SentimentAnalysis, CulturalContext
)
from ..models.vocabulary import VocabularyEntry, SearchFilters
from ..models.base import VocabularyCategory, Script


class TranslationSystem(TranslationSystemInterface):
    """Core translation system with bilingual capabilities."""
    
    def __init__(self, vocabulary_db: VocabularyDatabaseInterface):
        """Initialize the translation system.
        
        Args:
            vocabulary_db: Vocabulary database interface
        """
        self.vocabulary_db = vocabulary_db
        self._language_patterns = {
            'brij': ['राधे', 'कृष्ण', 'गोपी', 'वृंदावन', 'ब्रज'],
            'hindi': ['है', 'हैं', 'का', 'की', 'के', 'में', 'से'],
            'english': ['the', 'and', 'is', 'are', 'of', 'in', 'to']
        }
    
    async def translate_to_hindi(
        self, 
        brij_text: str, 
        context: Optional[Dict[str, Any]] = None
    ) -> TranslationResult:
        """Translate Brij text to Hindi with cultural context.
        
        Args:
            brij_text: Input Brij text
            context: Optional context information
            
        Returns:
            TranslationResult with Hindi translation
        """
        if not brij_text.strip():
            return self._create_empty_result(brij_text, "hindi")
        
        # Normalize input text
        normalized_text = self._normalize_text(brij_text)
        
        # Search for vocabulary entries
        search_filters = SearchFilters(
            categories=[],
            subcategories=[],
            verified_only=False,
            min_confidence=0.0,
            tags=[]
        )
        
        vocabulary_entries = await self.vocabulary_db.search_terms(
            normalized_text, search_filters
        )
        
        # Build translation
        hindi_translation = await self._build_translation(
            vocabulary_entries, normalized_text, "hindi"
        )
        
        # Calculate overall confidence
        confidence = self._calculate_confidence(vocabulary_entries, normalized_text)
        
        # Get cultural context
        cultural_contexts = await self._get_cultural_contexts(vocabulary_entries)
        
        return TranslationResult(
            original_text=brij_text,
            translations={"hindi": hindi_translation},
            cultural_context=cultural_contexts,
            confidence=confidence,
            alternatives=[]
        )
    
    async def translate_to_english(
        self, 
        brij_text: str, 
        context: Optional[Dict[str, Any]] = None
    ) -> TranslationResult:
        """Translate Brij text to English with cultural context.
        
        Args:
            brij_text: Input Brij text
            context: Optional context information
            
        Returns:
            TranslationResult with English translation
        """
        if not brij_text.strip():
            return self._create_empty_result(brij_text, "english")
        
        # Normalize input text
        normalized_text = self._normalize_text(brij_text)
        
        # Search for vocabulary entries
        search_filters = SearchFilters(
            categories=[],
            subcategories=[],
            verified_only=False,
            min_confidence=0.0,
            tags=[]
        )
        
        vocabulary_entries = await self.vocabulary_db.search_terms(
            normalized_text, search_filters
        )
        
        # Build translation
        english_translation = await self._build_translation(
            vocabulary_entries, normalized_text, "english"
        )
        
        # Calculate overall confidence
        confidence = self._calculate_confidence(vocabulary_entries, normalized_text)
        
        # Get cultural context
        cultural_contexts = await self._get_cultural_contexts(vocabulary_entries)
        
        return TranslationResult(
            original_text=brij_text,
            translations={"english": english_translation},
            cultural_context=cultural_contexts,
            confidence=confidence,
            alternatives=[]
        )
    
    async def translate_from_hindi(self, hindi_text: str) -> BrijTranslationResult:
        """Translate Hindi text to appropriate Brij expressions with sentiment awareness.
        
        Args:
            hindi_text: Input Hindi text
            
        Returns:
            BrijTranslationResult with Brij alternatives ranked by authenticity
        """
        if not hindi_text.strip():
            return BrijTranslationResult(
                original_text=hindi_text,
                brij_expressions=[],
                cultural_guidance=["Please provide text to translate."],
                confidence=0.0
            )
        
        # Analyze input sentiment for context-aware translation
        input_sentiment = await self._analyze_input_sentiment(hindi_text)
        
        # Search for vocabulary entries that match Hindi translation
        search_filters = SearchFilters(
            categories=[],
            subcategories=[],
            verified_only=False,
            min_confidence=0.0,
            tags=[]
        )
        
        # Search by Hindi translation field
        vocabulary_entries = await self._search_by_translation(
            hindi_text, "hindi", search_filters
        )
        
        # Filter entries based on sentiment appropriateness
        sentiment_filtered_entries = await self._filter_by_sentiment_appropriateness(
            vocabulary_entries, input_sentiment
        )
        
        # Build Brij alternatives with authenticity ranking
        brij_alternatives = await self._build_brij_alternatives(
            sentiment_filtered_entries, hindi_text
        )
        
        # Generate cultural guidance with sentiment considerations
        cultural_guidance = await self._generate_cultural_guidance_with_sentiment(
            sentiment_filtered_entries, hindi_text, input_sentiment
        )
        
        # Calculate confidence
        confidence = self._calculate_reverse_confidence(sentiment_filtered_entries, hindi_text)
        
        return BrijTranslationResult(
            original_text=hindi_text,
            brij_expressions=brij_alternatives,
            cultural_guidance=cultural_guidance,
            confidence=confidence
        )
    
    async def translate_from_english(self, english_text: str) -> BrijTranslationResult:
        """Translate English text to appropriate Brij expressions with sentiment awareness.
        
        Args:
            english_text: Input English text
            
        Returns:
            BrijTranslationResult with Brij alternatives ranked by authenticity
        """
        if not english_text.strip():
            return BrijTranslationResult(
                original_text=english_text,
                brij_expressions=[],
                cultural_guidance=["Please provide text to translate."],
                confidence=0.0
            )
        
        # Analyze input sentiment for context-aware translation
        input_sentiment = await self._analyze_input_sentiment(english_text)
        
        # Search for vocabulary entries that match English translation
        search_filters = SearchFilters(
            categories=[],
            subcategories=[],
            verified_only=False,
            min_confidence=0.0,
            tags=[]
        )
        
        # Search by English translation field
        vocabulary_entries = await self._search_by_translation(
            english_text, "english", search_filters
        )
        
        # Filter entries based on sentiment appropriateness
        sentiment_filtered_entries = await self._filter_by_sentiment_appropriateness(
            vocabulary_entries, input_sentiment
        )
        
        # Build Brij alternatives with authenticity ranking
        brij_alternatives = await self._build_brij_alternatives(
            sentiment_filtered_entries, english_text
        )
        
        # Generate cultural guidance with sentiment considerations
        cultural_guidance = await self._generate_cultural_guidance_with_sentiment(
            sentiment_filtered_entries, english_text, input_sentiment
        )
        
        # Calculate confidence
        confidence = self._calculate_reverse_confidence(sentiment_filtered_entries, english_text)
        
        return BrijTranslationResult(
            original_text=english_text,
            brij_expressions=brij_alternatives,
            cultural_guidance=cultural_guidance,
            confidence=confidence
        )
    
    async def detect_language(self, text: str) -> LanguageDetection:
        """Detect the language of input text.
        
        Args:
            text: Input text to analyze
            
        Returns:
            LanguageDetection result
        """
        if not text.strip():
            return LanguageDetection(
                detected_language="unknown",
                confidence=0.0,
                mixed_content=False,
                language_segments=[]
            )
        
        # Simple pattern-based language detection
        scores = {'brij': 0, 'hindi': 0, 'english': 0}
        
        text_lower = text.lower()
        
        for language, patterns in self._language_patterns.items():
            for pattern in patterns:
                if pattern.lower() in text_lower:
                    scores[language] += 1
        
        # Determine primary language
        max_score = max(scores.values())
        if max_score == 0:
            # Check script characteristics
            if any('\u0900' <= char <= '\u097F' for char in text):
                detected_language = "hindi"  # Devanagari script
                confidence = 0.7
            elif all(ord(char) < 128 for char in text):
                detected_language = "english"  # ASCII characters
                confidence = 0.6
            else:
                detected_language = "unknown"
                confidence = 0.0
        else:
            detected_language = max(scores, key=scores.get)
            confidence = min(max_score / len(text.split()) * 2, 1.0)
        
        # Check for mixed content
        mixed_content = sum(1 for score in scores.values() if score > 0) > 1
        
        return LanguageDetection(
            detected_language=detected_language,
            confidence=confidence,
            mixed_content=mixed_content,
            language_segments=[]
        )
    
    def _normalize_text(self, text: str) -> str:
        """Normalize input text for processing."""
        return text.strip().lower()
    
    async def _build_translation(
        self, 
        vocabulary_entries: List[VocabularyEntry], 
        original_text: str,
        target_language: str
    ) -> Translation:
        """Build translation from vocabulary entries."""
        if not vocabulary_entries:
            # Handle unknown terms
            await self.vocabulary_db.flag_unknown_term(original_text, "translation_request")
            
            return Translation(
                text=f"[Translation not found for: {original_text}]",
                pronunciation=None,
                sentiment=None,
                usage=[],
                confidence=0.0
            )
        
        # Use the best matching entry
        best_entry = max(vocabulary_entries, key=lambda e: e.confidence)
        
        # Get translation text
        if target_language == "hindi":
            translation_text = best_entry.hindi_translation
        else:  # english
            translation_text = best_entry.english_translation
        
        # Build pronunciation guide
        pronunciation = None
        if best_entry.pronunciation:
            pronunciation = best_entry.pronunciation
        
        # Analyze sentiment (basic implementation)
        sentiment = self._analyze_sentiment(best_entry)
        
        return Translation(
            text=translation_text,
            pronunciation=pronunciation,
            sentiment=sentiment,
            usage=[],
            confidence=best_entry.confidence
        )
    
    async def _search_by_translation(
        self, 
        text: str, 
        language: str, 
        filters: SearchFilters
    ) -> List[VocabularyEntry]:
        """Search vocabulary entries by translation text."""
        # This is a simplified implementation
        # In a real system, this would use more sophisticated matching
        all_entries = []
        
        # Get entries from different categories to search through
        for category in VocabularyCategory:
            category_entries = await self.vocabulary_db.get_terms_by_category(category)
            all_entries.extend(category_entries)
        
        # Filter entries that match the translation
        matching_entries = []
        text_lower = text.lower()
        
        for entry in all_entries:
            if language == "hindi" and text_lower in entry.hindi_translation.lower():
                matching_entries.append(entry)
            elif language == "english" and text_lower in entry.english_translation.lower():
                matching_entries.append(entry)
        
        # Sort by confidence
        matching_entries.sort(key=lambda e: e.confidence, reverse=True)
        
        return matching_entries[:10]  # Limit results
    
    async def _build_brij_alternatives(
        self, 
        vocabulary_entries: List[VocabularyEntry], 
        original_text: str
    ) -> List[AlternativeTranslation]:
        """Build Brij alternatives with enhanced authenticity ranking.
        
        Args:
            vocabulary_entries: List of vocabulary entries
            original_text: Original input text
            
        Returns:
            List of alternative translations ranked by authenticity
        """
        alternatives = []
        
        for entry in vocabulary_entries:
            # Create translation for Brij term
            brij_translation = Translation(
                text=entry.brij_term,
                pronunciation=entry.pronunciation,
                sentiment=self._analyze_sentiment(entry),
                usage=[],
                confidence=entry.confidence
            )
            
            # Calculate enhanced authenticity score
            authenticity_score = self._calculate_enhanced_authenticity_score(entry, original_text)
            
            # Create alternative with detailed context note
            alternative = AlternativeTranslation(
                translation=brij_translation,
                context_note=self._generate_detailed_context_note(entry),
                authenticity_score=authenticity_score
            )
            
            alternatives.append(alternative)
        
        # Sort by authenticity score (highest first)
        alternatives.sort(key=lambda a: a.authenticity_score, reverse=True)
        
        return alternatives
    
    def _calculate_enhanced_authenticity_score(
        self, 
        entry: VocabularyEntry, 
        original_text: str
    ) -> float:
        """Calculate enhanced authenticity score for Brij expression.
        
        Args:
            entry: Vocabulary entry to score
            original_text: Original input text for context
            
        Returns:
            Authenticity score between 0.0 and 1.0
        """
        base_score = entry.confidence
        
        # Factor 1: Verification status (verified entries are more authentic)
        if entry.verified:
            base_score = min(base_score * 1.25, 1.0)
        
        # Factor 2: Cultural context richness
        if entry.cultural_context:
            if entry.cultural_context.spiritual_significance:
                base_score = min(base_score * 1.15, 1.0)
            if entry.cultural_context.historical_background:
                base_score = min(base_score * 1.1, 1.0)
        
        # Factor 3: Category-based authenticity
        if entry.category == VocabularyCategory.DEVOTIONAL:
            base_score = min(base_score * 1.2, 1.0)
        elif entry.category == VocabularyCategory.CULTURAL:
            base_score = min(base_score * 1.15, 1.0)
        elif entry.category == VocabularyCategory.CEREMONIAL:
            base_score = min(base_score * 1.1, 1.0)
        
        # Factor 4: Source file authenticity (context files are more authentic)
        if entry.source_file and 'product.md' in entry.source_file:
            base_score = min(base_score * 1.1, 1.0)
        
        # Factor 5: Usage examples (entries with examples are more authentic)
        if entry.examples:
            base_score = min(base_score * 1.05, 1.0)
        
        # Factor 6: Traditional usage tags
        traditional_tags = ['traditional', 'classical', 'ancient', 'authentic']
        if any(tag in entry.tags for tag in traditional_tags):
            base_score = min(base_score * 1.1, 1.0)
        
        # Factor 7: Regional authenticity
        if hasattr(entry, 'regional_variant') and entry.regional_variant:
            # Vrindavan/Mathura variants get higher authenticity
            if 'vrindavan' in entry.regional_variant.lower() or 'mathura' in entry.regional_variant.lower():
                base_score = min(base_score * 1.15, 1.0)
        
        return min(base_score, 1.0)
    
    def _generate_detailed_context_note(self, entry: VocabularyEntry) -> str:
        """Generate detailed context note for alternative translation.
        
        Args:
            entry: Vocabulary entry to describe
            
        Returns:
            Detailed context note string
        """
        notes = []
        
        # Category information
        if entry.category == VocabularyCategory.DEVOTIONAL:
            notes.append("devotional/spiritual context")
        elif entry.category == VocabularyCategory.EVERYDAY:
            notes.append("everyday usage")
        elif entry.category == VocabularyCategory.CULTURAL:
            notes.append("cultural expression")
        elif entry.category == VocabularyCategory.CEREMONIAL:
            notes.append("ceremonial context")
        elif entry.category == VocabularyCategory.TOURISM:
            notes.append("tourism context")
        
        # Verification status
        if entry.verified:
            notes.append("verified authentic")
        else:
            notes.append("community contributed")
        
        # Cultural significance
        if entry.cultural_context and entry.cultural_context.spiritual_significance:
            notes.append("spiritually significant")
        
        # Formality level
        if "formal" in entry.tags:
            notes.append("formal usage")
        elif "casual" in entry.tags:
            notes.append("casual usage")
        
        # Regional information
        if hasattr(entry, 'regional_variant') and entry.regional_variant:
            notes.append(f"regional: {entry.regional_variant}")
        
        # Usage context
        if "ceremonial" in entry.tags:
            notes.append("ceremonial context")
        if "prayer" in entry.tags:
            notes.append("prayer context")
        
        return "; ".join(notes) if notes else "general usage"
    
    async def _generate_cultural_guidance(
        self, 
        vocabulary_entries: List[VocabularyEntry], 
        original_text: str
    ) -> List[str]:
        """Generate cultural appropriateness guidance."""
        guidance = []
        
        if not vocabulary_entries:
            guidance.append("No specific cultural guidance available for this expression.")
            return guidance
        
        # Check for devotional content
        devotional_entries = [
            e for e in vocabulary_entries 
            if e.category == VocabularyCategory.DEVOTIONAL
        ]
        
        if devotional_entries:
            guidance.append(
                "This expression has devotional significance. Use with respect in spiritual contexts."
            )
        
        # Check for formal/informal usage
        formal_entries = [
            e for e in vocabulary_entries 
            if "formal" in e.tags
        ]
        
        if formal_entries:
            guidance.append(
                "This is a formal expression. Appropriate for respectful or ceremonial contexts."
            )
        
        return guidance
    
    async def _analyze_input_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment of input text for context-aware translation.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary containing sentiment analysis results
        """
        sentiment = {
            'emotional_tone': 'neutral',
            'formality_level': 'informal',
            'spiritual_context': False,
            'devotional_intent': False
        }
        
        text_lower = text.lower()
        
        # Check for devotional keywords
        devotional_keywords = ['भगवान', 'god', 'divine', 'prayer', 'worship', 'blessed', 'sacred']
        if any(keyword in text_lower for keyword in devotional_keywords):
            sentiment['spiritual_context'] = True
            sentiment['devotional_intent'] = True
            sentiment['emotional_tone'] = 'reverent'
            sentiment['formality_level'] = 'formal'
        
        # Check for formal language indicators
        formal_indicators = ['please', 'kindly', 'respectfully', 'हमारे', 'आपका']
        if any(indicator in text_lower for indicator in formal_indicators):
            sentiment['formality_level'] = 'formal'
        
        # Check for emotional tone indicators
        positive_indicators = ['love', 'joy', 'happy', 'प्रेम', 'खुशी', 'आनंद']
        if any(indicator in text_lower for indicator in positive_indicators):
            sentiment['emotional_tone'] = 'positive'
        
        return sentiment
    
    async def _filter_by_sentiment_appropriateness(
        self, 
        vocabulary_entries: List[VocabularyEntry], 
        input_sentiment: Dict[str, Any]
    ) -> List[VocabularyEntry]:
        """Filter vocabulary entries based on sentiment appropriateness.
        
        Args:
            vocabulary_entries: List of vocabulary entries to filter
            input_sentiment: Analyzed sentiment of input text
            
        Returns:
            Filtered list of vocabulary entries
        """
        if not vocabulary_entries:
            return []
        
        filtered_entries = []
        
        for entry in vocabulary_entries:
            # Check if entry matches the sentiment context
            is_appropriate = True
            
            # If input has devotional intent, prefer devotional entries
            if input_sentiment['devotional_intent']:
                if entry.category == VocabularyCategory.DEVOTIONAL:
                    # Boost devotional entries for devotional input
                    filtered_entries.append(entry)
                elif entry.category == VocabularyCategory.EVERYDAY:
                    # Still include everyday entries but with lower priority
                    filtered_entries.append(entry)
            else:
                # For non-devotional input, include all appropriate entries
                if entry.category == VocabularyCategory.DEVOTIONAL:
                    # Check if devotional entry is appropriate for casual context
                    if 'casual' in entry.tags or not input_sentiment['spiritual_context']:
                        filtered_entries.append(entry)
                else:
                    filtered_entries.append(entry)
        
        # If no entries match sentiment, return original list
        if not filtered_entries:
            return vocabulary_entries
        
        return filtered_entries
    
    async def _generate_cultural_guidance_with_sentiment(
        self, 
        vocabulary_entries: List[VocabularyEntry], 
        original_text: str,
        input_sentiment: Dict[str, Any]
    ) -> List[str]:
        """Generate cultural guidance considering input sentiment.
        
        Args:
            vocabulary_entries: Vocabulary entries to analyze
            original_text: Original input text
            input_sentiment: Analyzed sentiment of input
            
        Returns:
            List of cultural guidance strings
        """
        guidance = []
        
        if not vocabulary_entries:
            guidance.append("No specific cultural guidance available for this expression.")
            guidance.append("Consider checking if this is a regional variant or newer expression.")
            return guidance
        
        # Sentiment-aware guidance
        if input_sentiment['devotional_intent']:
            guidance.append(
                "Your input suggests devotional intent. The suggested Brij expressions "
                "are appropriate for spiritual contexts."
            )
        
        if input_sentiment['formality_level'] == 'formal':
            formal_entries = [e for e in vocabulary_entries if 'formal' in e.tags]
            if formal_entries:
                guidance.append(
                    "Formal expressions are prioritized based on your input tone."
                )
        
        # Check for devotional content
        devotional_entries = [
            e for e in vocabulary_entries 
            if e.category == VocabularyCategory.DEVOTIONAL
        ]
        
        if devotional_entries:
            guidance.append(
                "These expressions have devotional significance. Use with respect in spiritual contexts."
            )
        
        # Check cultural appropriateness mismatch
        if not input_sentiment['spiritual_context'] and devotional_entries:
            guidance.append(
                "Note: Some suggestions are devotional expressions. Consider the context "
                "before using them in casual conversation."
            )
        
        # Ensure we always have at least one guidance item
        if not guidance:
            guidance.append("General cultural guidance: Use these expressions respectfully.")
        
        return guidance
    
    def _calculate_confidence(
        self, 
        vocabulary_entries: List[VocabularyEntry], 
        original_text: str
    ) -> float:
        """Calculate overall translation confidence."""
        if not vocabulary_entries:
            return 0.0
        
        # Use the highest confidence from matching entries
        max_confidence = max(entry.confidence for entry in vocabulary_entries)
        
        # Adjust based on exact match vs partial match
        exact_matches = [
            e for e in vocabulary_entries 
            if e.brij_term.lower() == original_text.lower()
        ]
        
        if exact_matches:
            return max_confidence
        else:
            return max_confidence * 0.8  # Reduce confidence for partial matches
    
    def _calculate_reverse_confidence(
        self, 
        vocabulary_entries: List[VocabularyEntry], 
        original_text: str
    ) -> float:
        """Calculate confidence for reverse translation."""
        if not vocabulary_entries:
            return 0.0
        
        # Average confidence of matching entries
        total_confidence = sum(entry.confidence for entry in vocabulary_entries)
        return min(total_confidence / len(vocabulary_entries), 1.0)
    
    def _calculate_authenticity_score(self, entry: VocabularyEntry) -> float:
        """Calculate authenticity score for Brij expression."""
        score = entry.confidence
        
        # Boost score for verified entries
        if entry.verified:
            score = min(score * 1.2, 1.0)
        
        # Boost score for entries with cultural context
        if entry.cultural_context:
            score = min(score * 1.1, 1.0)
        
        # Boost score for devotional content
        if entry.category == VocabularyCategory.DEVOTIONAL:
            score = min(score * 1.15, 1.0)
        
        return score
    
    def _analyze_sentiment(self, entry: VocabularyEntry) -> Optional[SentimentAnalysis]:
        """Analyze sentiment of vocabulary entry."""
        # Basic sentiment analysis based on category and tags
        emotional_tone = "neutral"
        spiritual_intensity = 0.0
        cultural_formality = "informal"
        devotional_context = False
        
        if entry.category == VocabularyCategory.DEVOTIONAL:
            emotional_tone = "reverent"
            spiritual_intensity = 0.8
            cultural_formality = "formal"
            devotional_context = True
        elif entry.category == VocabularyCategory.EVERYDAY:
            emotional_tone = "casual"
            spiritual_intensity = 0.1
            cultural_formality = "informal"
        
        # Adjust based on tags
        if "formal" in entry.tags:
            cultural_formality = "formal"
        if "spiritual" in entry.tags:
            spiritual_intensity = min(spiritual_intensity + 0.3, 1.0)
        
        return SentimentAnalysis(
            emotional_tone=emotional_tone,
            spiritual_intensity=spiritual_intensity,
            cultural_formality=cultural_formality,
            devotional_context=devotional_context
        )
    
    def _generate_context_note(self, entry: VocabularyEntry) -> str:
        """Generate context note for alternative translation."""
        notes = []
        
        if entry.category == VocabularyCategory.DEVOTIONAL:
            notes.append("devotional context")
        elif entry.category == VocabularyCategory.EVERYDAY:
            notes.append("everyday usage")
        
        if entry.verified:
            notes.append("verified")
        
        if entry.cultural_context and entry.cultural_context.spiritual_significance:
            notes.append("spiritual significance")
        
        return ", ".join(notes) if notes else "general usage"
    
    async def _get_cultural_contexts(
        self, 
        vocabulary_entries: List[VocabularyEntry]
    ) -> List[CulturalContext]:
        """Extract cultural contexts from vocabulary entries."""
        contexts = []
        
        for entry in vocabulary_entries:
            if entry.cultural_context:
                contexts.append(entry.cultural_context)
        
        return contexts
    
    def _create_empty_result(self, original_text: str, target_language: str) -> TranslationResult:
        """Create empty translation result for empty input."""
        empty_translation = Translation(
            text="",
            pronunciation=None,
            sentiment=None,
            usage=[],
            confidence=0.0
        )
        
        return TranslationResult(
            original_text=original_text,
            translations={target_language: empty_translation},
            cultural_context=[],
            confidence=0.0,
            alternatives=[]
        )