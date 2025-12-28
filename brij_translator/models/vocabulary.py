"""Vocabulary and database-related models."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, model_validator

from .base import BaseEntity, VocabularyCategory, ContextType
from .translation import (
    PronunciationGuide, CulturalContext, Translation
)


class UsageExample(BaseModel):
    """Example of vocabulary usage."""
    brij_sentence: str = Field(..., description="Example sentence in Brij")
    hindi_translation: str = Field(..., description="Hindi translation")
    english_translation: str = Field(..., description="English translation")
    context: str = Field(..., description="Usage context")
    cultural_note: Optional[str] = Field(None, description="Cultural note")


class VocabularyEntry(BaseEntity):
    """Entry in the vocabulary database."""
    brij_term: str = Field(..., min_length=1, description="Brij language term")
    hindi_translation: str = Field(..., min_length=1, description="Hindi translation")
    english_translation: str = Field(..., min_length=1, description="English translation")
    category: VocabularyCategory
    subcategory: str = Field(..., min_length=1, description="Specific subcategory")
    pronunciation: Optional[PronunciationGuide] = None
    cultural_context: Optional[CulturalContext] = None
    examples: List[UsageExample] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list, description="Searchable tags")
    contributor: Optional[str] = Field(None, description="Contributor ID")
    verified: bool = Field(default=False, description="Expert verification status")
    source_file: Optional[str] = Field(None, description="Source context file")
    confidence: float = Field(default=0.5, ge=0.0, le=1.0, description="Confidence based on source")
    needs_review: bool = Field(default=False, description="Needs cultural expert review")
    
    def validate_category_subcategory(self) -> 'VocabularyEntry':
        """Validate that subcategory is appropriate for the category."""
        valid_subcategories = {
            VocabularyCategory.DEVOTIONAL: [
                "prayers", "mantras", "bhajans", "leelas", "names_of_deities", 
                "spiritual_concepts", "religious_practices"
            ],
            VocabularyCategory.EVERYDAY: [
                "greetings", "family_relations", "food", "household", "emotions", 
                "common_expressions", "local_customs"
            ],
            VocabularyCategory.CULTURAL: [
                "festivals", "traditions", "art_forms", "literature", "music", 
                "dance", "historical_references"
            ],
            VocabularyCategory.TOURISM: [
                "directions", "temple_terms", "local_sites", "etiquette", 
                "travel_phrases", "accommodation", "transportation"
            ],
            VocabularyCategory.SEASONAL: [
                "weather", "agriculture", "seasonal_activities", "nature", 
                "seasonal_festivals"
            ],
            VocabularyCategory.CEREMONIAL: [
                "wedding", "birth", "coming_of_age", "funeral", "religious_ceremonies", 
                "life_events"
            ]
        }
        
        if self.category in valid_subcategories:
            if self.subcategory not in valid_subcategories[self.category]:
                # Allow custom subcategories but flag for review
                self.needs_review = True
        
        return self
    
    @model_validator(mode='after')
    def validate_confidence_and_review(self) -> 'VocabularyEntry':
        """Validate confidence scoring and review requirements."""
        # Flag for review if confidence is low
        if self.confidence < 0.3:
            self.needs_review = True
        
        # Flag for review if no cultural context for devotional/cultural terms
        if (self.category in [VocabularyCategory.DEVOTIONAL, VocabularyCategory.CULTURAL] 
            and not self.cultural_context):
            self.needs_review = True
        
        return self


class SearchFilters(BaseModel):
    """Filters for vocabulary search."""
    categories: List[VocabularyCategory] = Field(default_factory=list)
    subcategories: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)
    verified_only: bool = Field(default=False)
    min_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    context_types: List[ContextType] = Field(default_factory=list)


class LoadResult(BaseModel):
    """Result of loading vocabulary from context files."""
    terms_loaded: int = Field(ge=0, description="Number of terms successfully loaded")
    terms_skipped: int = Field(ge=0, description="Number of terms skipped")
    errors: List[str] = Field(default_factory=list, description="Error messages")
    unknown_cultural_references: List[str] = Field(
        default_factory=list, 
        description="Cultural references not found in context"
    )


class SeasonalInfo(BaseModel):
    """Seasonal context information."""
    season: str = Field(..., description="Season name")
    months: List[str] = Field(default_factory=list, description="Associated months")
    associated_festivals: List[str] = Field(default_factory=list)


class LocationInfo(BaseModel):
    """Location-specific information."""
    area: str = Field(..., description="Area or region name")
    temples: List[str] = Field(default_factory=list, description="Associated temples")
    cultural_sites: List[str] = Field(default_factory=list)
    local_customs: List[str] = Field(default_factory=list)


class ContextualVocabulary(BaseEntity):
    """Context-specific vocabulary collection."""
    context_type: ContextType
    context_name: str = Field(..., description="Name of the context")
    terms: List[VocabularyEntry] = Field(default_factory=list)
    description: str = Field(..., description="Context description")
    cultural_significance: str = Field(..., description="Cultural importance")
    seasonality: Optional[SeasonalInfo] = None
    location: Optional[LocationInfo] = None


class UnknownTermFlag(BaseEntity):
    """Flag for unknown terms needing attention."""
    term: str = Field(..., description="Unknown Brij term")
    context: str = Field(..., description="Context where term was encountered")
    user_query: str = Field(..., description="Original user query")
    frequency: int = Field(default=1, ge=1, description="Number of times flagged")
    priority: str = Field(default="medium", description="Priority level")
    suggested_for_context_file: bool = Field(
        default=False, 
        description="Suggested for context file addition"
    )