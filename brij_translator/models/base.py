"""Base models and common types for the Brij Language Translator."""

from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class VocabularyCategory(str, Enum):
    """Categories for organizing Brij vocabulary."""
    DEVOTIONAL = "devotional"
    EVERYDAY = "everyday"
    CULTURAL = "cultural"
    TOURISM = "tourism"
    SEASONAL = "seasonal"
    CEREMONIAL = "ceremonial"


class ContextType(str, Enum):
    """Types of cultural contexts."""
    FESTIVAL = "festival"
    SONG = "song"
    SEASONAL = "seasonal"
    CEREMONIAL = "ceremonial"
    REGIONAL = "regional"
    TOURISM = "tourism"


class Script(str, Enum):
    """Script types for phonetic guides."""
    HINDI = "hindi"
    ENGLISH = "english"
    DEVANAGARI = "devanagari"


class AudioFormat(str, Enum):
    """Supported audio formats."""
    MP3 = "mp3"
    WAV = "wav"
    OGG = "ogg"


class AudioQuality(str, Enum):
    """Audio quality levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ComplexityLevel(str, Enum):
    """Expression complexity levels."""
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"


class VerificationStatus(str, Enum):
    """Verification status for translations."""
    UNVERIFIED = "unverified"
    COMMUNITY_VERIFIED = "community_verified"
    EXPERT_VERIFIED = "expert_verified"


class AuthorityLevel(str, Enum):
    """Authority levels for context sources."""
    EXPERT_VERIFIED = "expert_verified"
    COMMUNITY_VALIDATED = "community_validated"
    PRELIMINARY = "preliminary"
    NEEDS_REVIEW = "needs_review"


class ContributionType(str, Enum):
    """Types of community contributions."""
    NEW_TERM = "new_term"
    TRANSLATION_UPDATE = "translation_update"
    CULTURAL_CONTEXT = "cultural_context"
    PRONUNCIATION = "pronunciation"
    USAGE_EXAMPLE = "usage_example"
    CONTEXT_FILE_SUGGESTION = "context_file_suggestion"


class ModerationStatus(str, Enum):
    """Moderation status for contributions."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    NEEDS_REVIEW = "needs_review"
    FLAGGED_FOR_CONTEXT_UPDATE = "flagged_for_context_update"


class Priority(str, Enum):
    """Priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class BaseEntity(BaseModel):
    """Base class for all entities with common fields."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        use_enum_values=True
    )
    
    id: str = Field(..., description="Unique identifier")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    def update_timestamp(self) -> None:
        """Update the updated_at timestamp."""
        self.updated_at = datetime.utcnow()