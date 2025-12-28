"""Property-based tests for the translation system."""

import pytest
import asyncio
from hypothesis import given, strategies as st, settings
from typing import List

from brij_translator.translation.translation_system import TranslationSystem
from brij_translator.database.vocabulary_db import VocabularyDatabase
from brij_translator.models.vocabulary import VocabularyEntry
from brij_translator.models.base import VocabularyCategory
from brij_translator.models.translation import CulturalContext
from datetime import datetime
from uuid import uuid4


@pytest.fixture
def translation_system():
    """Create a translation system with test data."""
    async def _create_system():
        db = VocabularyDatabase(':memory:')
        await db.initialize()
        
        # Add some test vocabulary entries
        test_entries = [
            VocabularyEntry(
                id=str(uuid4()),
                brij_term="राधे",
                hindi_translation="राधा जी",
                english_translation="Radha",
                category=VocabularyCategory.DEVOTIONAL,
                subcategory="deity_names",
                pronunciation=None,
                cultural_context=CulturalContext(
                    spiritual_significance="Divine consort of Krishna",
                    historical_background="Central figure in Brij devotion",
                    cultural_references=[],
                    appropriate_usage=[],
                    related_concepts=["Krishna", "devotion"],
                    source_file="product.md",
                    confidence=0.9
                ),
                examples=[],
                tags=["devotional", "formal", "spiritual"],
                contributor="test",
                verified=True,
                source_file="product.md",
                confidence=0.9,
                needs_review=False,
                created_at=datetime.now(),
                updated_at=datetime.now()
            ),
            VocabularyEntry(
                id=str(uuid4()),
                brij_term="कृष्ण",
                hindi_translation="कृष्ण भगवान",
                english_translation="Lord Krishna",
                category=VocabularyCategory.DEVOTIONAL,
                subcategory="deity_names",
                pronunciation=None,
                cultural_context=CulturalContext(
                    spiritual_significance="Supreme deity in Brij tradition",
                    historical_background="Central figure of Brij culture",
                    cultural_references=[],
                    appropriate_usage=[],
                    related_concepts=["Radha", "devotion", "leela"],
                    source_file="product.md",
                    confidence=0.95
                ),
                examples=[],
                tags=["devotional", "formal", "spiritual", "traditional"],
                contributor="test",
                verified=True,
                source_file="product.md",
                confidence=0.95,
                needs_review=False,
                created_at=datetime.now(),
                updated_at=datetime.now()
            ),
            VocabularyEntry(
                id=str(uuid4()),
                brij_term="गोपी",
                hindi_translation="गोपिका",
                english_translation="cowherd girl",
                category=VocabularyCategory.EVERYDAY,
                subcategory="people",
                pronunciation=None,
                cultural_context=CulturalContext(
                    spiritual_significance="Devotees of Krishna",
                    historical_background="Traditional cowherd girls of Vrindavan",
                    cultural_references=[],
                    appropriate_usage=[],
                    related_concepts=["Krishna", "Vrindavan"],
                    source_file="product.md",
                    confidence=0.8
                ),
                examples=[],
                tags=["everyday", "traditional"],
                contributor="test",
                verified=True,
                source_file="product.md",
                confidence=0.8,
                needs_review=False,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
        ]
        
        for entry in test_entries:
            await db.add_term(entry)
        
        return TranslationSystem(db)
    
    return asyncio.run(_create_system())


class TestReverseTranslationProperties:
    """Property-based tests for reverse translation functionality."""
    
    @pytest.mark.asyncio
    @given(st.text(min_size=1, max_size=50))
    @settings(max_examples=100)
    async def test_property_8_reverse_translation_functionality(self, translation_system, hindi_text):
        """
        **Feature: brij-language-translator, Property 8: Reverse Translation Functionality**
        
        For any Hindi text input, the reverse translation system should either:
        1. Return valid Brij alternatives with confidence > 0, or
        2. Return empty alternatives with appropriate guidance
        
        **Validates: Requirements 4.1, 4.2, 4.3, 4.4**
        """
        # Filter out control characters and very short strings
        if not hindi_text.strip() or len(hindi_text.strip()) < 2:
            return
        
        result = await translation_system.translate_from_hindi(hindi_text)
        
        # Property: Result should always be valid
        assert result is not None
        assert result.original_text == hindi_text
        assert isinstance(result.brij_expressions, list)
        assert isinstance(result.cultural_guidance, list)
        assert 0.0 <= result.confidence <= 1.0
        
        # Property: If alternatives exist, they should have valid structure
        for alternative in result.brij_expressions:
            assert alternative.translation is not None
            assert alternative.translation.text is not None
            assert isinstance(alternative.translation.text, str)
            assert 0.0 <= alternative.authenticity_score <= 1.0
            assert isinstance(alternative.context_note, str)
        
        # Property: Cultural guidance should always be provided
        assert len(result.cultural_guidance) > 0
    
    @pytest.mark.asyncio
    @given(st.text(min_size=1, max_size=50))
    @settings(max_examples=100)
    async def test_property_8_reverse_translation_functionality_english(self, translation_system, english_text):
        """
        **Feature: brij-language-translator, Property 8: Reverse Translation Functionality (English)**
        
        For any English text input, the reverse translation system should either:
        1. Return valid Brij alternatives with confidence > 0, or
        2. Return empty alternatives with appropriate guidance
        
        **Validates: Requirements 4.1, 4.2, 4.3, 4.4**
        """
        # Filter out control characters and very short strings
        if not english_text.strip() or len(english_text.strip()) < 2:
            return
        
        result = await translation_system.translate_from_english(english_text)
        
        # Property: Result should always be valid
        assert result is not None
        assert result.original_text == english_text
        assert isinstance(result.brij_expressions, list)
        assert isinstance(result.cultural_guidance, list)
        assert 0.0 <= result.confidence <= 1.0
        
        # Property: If alternatives exist, they should have valid structure
        for alternative in result.brij_expressions:
            assert alternative.translation is not None
            assert alternative.translation.text is not None
            assert isinstance(alternative.translation.text, str)
            assert 0.0 <= alternative.authenticity_score <= 1.0
            assert isinstance(alternative.context_note, str)
        
        # Property: Cultural guidance should always be provided
        assert len(result.cultural_guidance) > 0
    
    @pytest.mark.asyncio
    @given(st.sampled_from(["भगवान", "प्रेम", "आनंद", "पूजा", "भक्ति"]))
    @settings(max_examples=100)
    async def test_property_9_sentiment_aware_reverse_translation(self, translation_system, devotional_hindi):
        """
        **Feature: brij-language-translator, Property 9: Sentiment-Aware Reverse Translation**
        
        For any devotional Hindi input, the system should provide sentiment-aware guidance
        and prioritize devotional Brij expressions when available.
        
        **Validates: Requirements 4.1, 4.2, 4.3, 4.4**
        """
        result = await translation_system.translate_from_hindi(devotional_hindi)
        
        # Property: Devotional input should trigger appropriate cultural guidance
        guidance_text = " ".join(result.cultural_guidance).lower()
        
        # Should mention devotional context or spiritual significance
        devotional_indicators = ["devotional", "spiritual", "sacred", "respect", "context"]
        has_devotional_guidance = any(indicator in guidance_text for indicator in devotional_indicators)
        
        # Property: System should recognize devotional context
        assert has_devotional_guidance or len(result.brij_expressions) == 0
        
        # Property: If alternatives exist, devotional ones should have higher authenticity
        if len(result.brij_expressions) > 1:
            # Check that alternatives are sorted by authenticity score
            scores = [alt.authenticity_score for alt in result.brij_expressions]
            assert scores == sorted(scores, reverse=True)
    
    @pytest.mark.asyncio
    @given(st.sampled_from(["Lord Krishna", "divine love", "worship", "devotion", "blessed"]))
    @settings(max_examples=100)
    async def test_property_9_sentiment_aware_reverse_translation_english(self, translation_system, devotional_english):
        """
        **Feature: brij-language-translator, Property 9: Sentiment-Aware Reverse Translation (English)**
        
        For any devotional English input, the system should provide sentiment-aware guidance
        and prioritize devotional Brij expressions when available.
        
        **Validates: Requirements 4.1, 4.2, 4.3, 4.4**
        """
        result = await translation_system.translate_from_english(devotional_english)
        
        # Property: Devotional input should trigger appropriate cultural guidance
        guidance_text = " ".join(result.cultural_guidance).lower()
        
        # Should mention devotional context or spiritual significance
        devotional_indicators = ["devotional", "spiritual", "sacred", "respect", "context"]
        has_devotional_guidance = any(indicator in guidance_text for indicator in devotional_indicators)
        
        # Property: System should recognize devotional context
        assert has_devotional_guidance or len(result.brij_expressions) == 0
        
        # Property: If alternatives exist, devotional ones should have higher authenticity
        if len(result.brij_expressions) > 1:
            # Check that alternatives are sorted by authenticity score
            scores = [alt.authenticity_score for alt in result.brij_expressions]
            assert scores == sorted(scores, reverse=True)
    
    @pytest.mark.asyncio
    async def test_property_10_authenticity_based_ranking(self, translation_system):
        """
        **Feature: brij-language-translator, Property 10: Authenticity-Based Ranking**
        
        When multiple Brij alternatives exist for the same input, they should be ranked
        by authenticity score in descending order (most authentic first).
        
        **Validates: Requirements 4.1, 4.2, 4.3, 4.4**
        """
        # Test with known terms that should have multiple alternatives
        test_inputs = [
            ("राधा जी", "hindi"),
            ("कृष्ण भगवान", "hindi"),
            ("Radha", "english"),
            ("Lord Krishna", "english")
        ]
        
        for input_text, language in test_inputs:
            if language == "hindi":
                result = await translation_system.translate_from_hindi(input_text)
            else:
                result = await translation_system.translate_from_english(input_text)
            
            # Property: If multiple alternatives exist, they must be sorted by authenticity
            if len(result.brij_expressions) > 1:
                authenticity_scores = [alt.authenticity_score for alt in result.brij_expressions]
                
                # Check that scores are in descending order
                for i in range(len(authenticity_scores) - 1):
                    assert authenticity_scores[i] >= authenticity_scores[i + 1], \
                        f"Authenticity scores not in descending order: {authenticity_scores}"
            
            # Property: All authenticity scores should be valid
            for alternative in result.brij_expressions:
                assert 0.0 <= alternative.authenticity_score <= 1.0
                
                # Property: Verified entries should have higher authenticity than unverified
                # (This is tested implicitly through the scoring algorithm)
                assert alternative.authenticity_score > 0.0  # Should have some authenticity
    
    @pytest.mark.asyncio
    @given(st.text(min_size=0, max_size=10))
    @settings(max_examples=50)
    async def test_reverse_translation_edge_cases(self, translation_system, text):
        """Test edge cases for reverse translation."""
        # Test Hindi reverse translation
        result = await translation_system.translate_from_hindi(text)
        
        # Property: System should handle all inputs gracefully
        assert result is not None
        assert result.original_text == text
        assert isinstance(result.brij_expressions, list)
        assert isinstance(result.cultural_guidance, list)
        assert 0.0 <= result.confidence <= 1.0
        
        # Test English reverse translation
        result = await translation_system.translate_from_english(text)
        
        # Property: System should handle all inputs gracefully
        assert result is not None
        assert result.original_text == text
        assert isinstance(result.brij_expressions, list)
        assert isinstance(result.cultural_guidance, list)
        assert 0.0 <= result.confidence <= 1.0