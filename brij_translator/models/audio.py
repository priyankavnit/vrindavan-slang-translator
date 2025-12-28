"""Audio processing related models."""

from typing import List, Optional
from pydantic import BaseModel, Field

from .base import AudioFormat, AudioQuality, Script


class Syllable(BaseModel):
    """Individual syllable information."""
    text: str = Field(..., description="Syllable text")
    phonetic: str = Field(..., description="Phonetic representation")
    duration: Optional[float] = Field(None, description="Duration in seconds")
    stress_level: int = Field(default=0, ge=0, le=3, description="Stress level (0-3)")


class StressMarker(BaseModel):
    """Stress marker for pronunciation."""
    syllable_index: int = Field(ge=0, description="Index of stressed syllable")
    stress_type: str = Field(..., description="Type of stress (primary, secondary)")
    intensity: float = Field(ge=0.0, le=1.0, description="Stress intensity")


class AudioData(BaseModel):
    """Audio file information."""
    audio_url: str = Field(..., description="URL or path to audio file")
    duration: float = Field(gt=0, description="Duration in seconds")
    format: AudioFormat
    quality: AudioQuality
    sample_rate: Optional[int] = Field(None, description="Sample rate in Hz")
    file_size: Optional[int] = Field(None, description="File size in bytes")


class PhoneticGuide(BaseModel):
    """Comprehensive phonetic guide."""
    script: Script
    phonetic_text: str = Field(..., description="Full phonetic representation")
    syllables: List[Syllable] = Field(default_factory=list)
    stress_markers: List[StressMarker] = Field(default_factory=list)
    pronunciation_notes: Optional[str] = Field(None, description="Additional pronunciation notes")


class SyllableData(BaseModel):
    """Detailed syllable breakdown."""
    original_text: str = Field(..., description="Original text")
    syllables: List[Syllable] = Field(..., description="Syllable breakdown")
    total_syllables: int = Field(ge=1, description="Total number of syllables")
    primary_stress: Optional[int] = Field(None, description="Primary stress syllable index")
    secondary_stress: List[int] = Field(default_factory=list, description="Secondary stress indices")


class PronunciationScore(BaseModel):
    """Pronunciation accuracy score."""
    overall_score: float = Field(ge=0.0, le=1.0, description="Overall pronunciation accuracy")
    syllable_scores: List[float] = Field(default_factory=list, description="Per-syllable scores")
    feedback: List[str] = Field(default_factory=list, description="Improvement suggestions")
    areas_for_improvement: List[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0, description="Scoring confidence")