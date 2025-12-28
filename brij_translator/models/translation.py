"""Translation-related data models."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

from .base import (
    BaseEntity, VocabularyCategory, ComplexityLevel, 
    VerificationStatus, Script
)


class PronunciationGuide(BaseModel):
    """Phonetic pronunciation guide."""
    script: Script
    phonetic_text: str = Field(..., description="Phonetic representation")
    syllables: List[str] = Field(default_factory=list)
    stress_markers: List[int] = Field(default_factory=list, description="Syllable indices with stress")


class SentimentAnalysis(BaseModel):
    """Sentiment and emotional tone analysis."""
    emotional_tone: str = Field(..., description="Primary emotional tone")
    spiritual_intensity: float = Field(ge=0.0, le=1.0, description="Spiritual content intensity")
    cultural_formality: str = Field(..., description="Level of cultural formality")
    devotional_context: bool = Field(default=False, description="Whether expression is devotional")


class UsageContext(BaseModel):
    """Context for appropriate usage."""
    situation: str = Field(..., description="Appropriate usage situation")
    formality_level: str = Field(..., description="Required formality level")
    cultural_notes: Optional[str] = Field(None, description="Cultural usage notes")
    examples: List[str] = Field(default_factory=list, description="Usage examples")


class CulturalReference(BaseModel):
    """Reference to cultural or spiritual concepts."""
    concept: str = Field(..., description="Referenced concept")
    description: str = Field(..., description="Description of the concept")
    significance: str = Field(..., description="Cultural/spiritual significance")
    related_terms: List[str] = Field(default_factory=list)


class CulturalContext(BaseModel):
    """Cultural and spiritual context information."""
    spiritual_significance: Optional[str] = Field(None, description="Spiritual meaning")
    historical_background: Optional[str] = Field(None, description="Historical context")
    cultural_references: List[CulturalReference] = Field(default_factory=list)
    appropriate_usage: List[UsageContext] = Field(default_factory=list)
    related_concepts: List[str] = Field(default_factory=list)
    source_file: Optional[str] = Field(None, description="Source context file")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence based on source quality")


class Translation(BaseModel):
    """Individual translation with metadata."""
    text: str = Field(..., description="Translated text")
    pronunciation: Optional[PronunciationGuide] = None
    sentiment: Optional[SentimentAnalysis] = None
    usage: List[UsageContext] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0, description="Translation confidence")


class AlternativeTranslation(BaseModel):
    """Alternative translation option."""
    translation: Translation
    context_note: str = Field(..., description="Context explaining this alternative")
    authenticity_score: float = Field(ge=0.0, le=1.0, description="Traditional authenticity score")


class BrijExpression(BaseEntity):
    """Brij language expression."""
    text: str = Field(..., description="Original Brij text")
    normalized_text: str = Field(..., description="Normalized form")
    category: VocabularyCategory
    complexity: ComplexityLevel
    regional_variant: Optional[str] = Field(None, description="Regional variation")
    metadata: Dict[str, Any] = Field(default_factory=dict)


class TranslationResult(BaseModel):
    """Complete translation result."""
    original_text: str = Field(..., description="Original Brij text")
    translations: Dict[str, Translation] = Field(
        ..., 
        description="Translations by language (hindi, english)"
    )
    cultural_context: List[CulturalContext] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0, description="Overall confidence")
    alternatives: List[AlternativeTranslation] = Field(default_factory=list)


class BrijTranslationResult(BaseModel):
    """Result for reverse translation to Brij."""
    original_text: str = Field(..., description="Original Hindi/English text")
    brij_expressions: List[AlternativeTranslation] = Field(
        ..., 
        description="Brij alternatives ranked by authenticity"
    )
    cultural_guidance: List[str] = Field(
        default_factory=list, 
        description="Cultural appropriateness guidance"
    )
    confidence: float = Field(ge=0.0, le=1.0, description="Overall confidence")


class TranslationPair(BaseEntity):
    """Paired translation entry."""
    brij_expression: BrijExpression
    hindi_translation: Translation
    english_translation: Translation
    confidence: float = Field(ge=0.0, le=1.0)
    verification_status: VerificationStatus
    cultural_context: Optional[CulturalContext] = None


class LanguageDetection(BaseModel):
    """Language detection result."""
    detected_language: str = Field(..., description="Detected language code")
    confidence: float = Field(ge=0.0, le=1.0, description="Detection confidence")
    mixed_content: bool = Field(default=False, description="Whether content is mixed language")
    language_segments: List[Dict[str, Any]] = Field(
        default_factory=list, 
        description="Segments by language if mixed"
    )