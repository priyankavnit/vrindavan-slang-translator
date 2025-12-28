"""Tests for data models."""

import pytest
from hypothesis import given, strategies as st
from datetime import datetime

from brij_translator.models.base import (
    VocabularyCategory, ContextType, BaseEntity
)
from brij_translator.models.vocabulary import VocabularyEntry, SearchFilters
from brij_translator.models.translation import (
    TranslationResult, BrijExpression, Translation
)


class TestBaseModels:
    """Test base model functionality."""
    
    def test_vocabulary_category_enum(self):
        """Test VocabularyCategory enum values."""
        assert VocabularyCategory.DEVOTIONAL == "devotional"
        assert VocabularyCategory.EVERYDAY == "everyday"
        assert VocabularyCategory.CULTURAL == "cultural"
        assert VocabularyCategory.TOURISM == "tourism"
    
    def test_context_type_enum(self):
        """Test ContextType enum values."""
        assert ContextType.FESTIVAL == "festival"
        assert ContextType.SONG == "song"
        assert ContextType.SEASONAL == "seasonal"
    
    def test_base_entity_timestamp_update(self):
        """Test BaseEntity timestamp update functionality."""
        # Create a mock entity for testing
        class TestEntity(BaseEntity):
            name: str = "test"
        
        entity = TestEntity(id="test-1", name="test")
        original_time = entity.updated_at
        
        # Update timestamp
        entity.update_timestamp()
        
        # Verify timestamp was updated
        assert entity.updated_at > original_time


class TestVocabularyModels:
    """Test vocabulary-related models."""
    
    def test_vocabulary_entry_creation(self, sample_vocabulary_entry):
        """Test VocabularyEntry model creation."""
        entry = VocabularyEntry(**sample_vocabulary_entry)
        
        assert entry.brij_term == "राधे राधे"
        assert entry.category == VocabularyCategory.EVERYDAY
        assert entry.verified is True
        assert entry.confidence == 0.95
    
    def test_search_filters_defaults(self):
        """Test SearchFilters default values."""
        filters = SearchFilters()
        
        assert filters.categories == []
        assert filters.verified_only is False
        assert filters.min_confidence == 0.0
    
    @given(
        confidence=st.floats(min_value=0.0, max_value=1.0),
        verified=st.booleans()
    )
    def test_vocabulary_entry_property_validation(self, confidence, verified):
        """Property test for VocabularyEntry validation."""
        entry_data = {
            "id": "test-prop",
            "brij_term": "test term",
            "hindi_translation": "test hindi",
            "english_translation": "test english",
            "category": "everyday",
            "subcategory": "test",
            "confidence": confidence,
            "verified": verified,
            "needs_review": False
        }
        
        entry = VocabularyEntry(**entry_data)
        
        # Verify confidence is within valid range
        assert 0.0 <= entry.confidence <= 1.0
        assert entry.verified == verified


class TestTranslationModels:
    """Test translation-related models."""
    
    def test_translation_result_creation(self, sample_translation_result):
        """Test TranslationResult model creation."""
        result = TranslationResult(**sample_translation_result)
        
        assert result.original_text == "राधे राधे"
        assert "hindi" in result.translations
        assert "english" in result.translations
        assert result.confidence == 0.95
    
    def test_translation_model_validation(self):
        """Test Translation model field validation."""
        translation = Translation(
            text="test translation",
            confidence=0.8
        )
        
        assert translation.text == "test translation"
        assert translation.confidence == 0.8
    
    @given(
        confidence=st.floats(min_value=0.0, max_value=1.0),
        text=st.text(min_size=1, max_size=100)
    )
    def test_translation_property_validation(self, confidence, text):
        """Property test for Translation model validation."""
        translation = Translation(
            text=text,
            confidence=confidence
        )
        
        assert 0.0 <= translation.confidence <= 1.0
        assert len(translation.text) >= 1