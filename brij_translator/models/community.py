"""Community contribution and moderation models."""

from typing import List, Optional, Union, Any
from pydantic import BaseModel, Field

from .base import (
    BaseEntity, ContributionType, ModerationStatus, 
    Priority, AuthorityLevel
)
from .vocabulary import VocabularyEntry
from .translation import CulturalContext


class CulturalAnnotation(BaseEntity):
    """Cultural annotation for expressions."""
    expression_id: str = Field(..., description="ID of associated expression")
    annotation_type: str = Field(..., description="Type of annotation")
    content: str = Field(..., description="Annotation content")
    references: List[str] = Field(default_factory=list, description="Cultural references")
    contributor: str = Field(..., description="Contributor ID")
    verified: bool = Field(default=False, description="Expert verification status")


class UserContribution(BaseEntity):
    """User contribution to the system."""
    user_id: str = Field(..., description="Contributing user ID")
    contribution_type: ContributionType
    content: Union[VocabularyEntry, CulturalAnnotation, dict] = Field(
        ..., 
        description="Contribution content"
    )
    status: ModerationStatus = Field(default=ModerationStatus.PENDING)
    submitted_at: str = Field(..., description="Submission timestamp")
    reviewed_at: Optional[str] = Field(None, description="Review timestamp")
    reviewer_id: Optional[str] = Field(None, description="Reviewer ID")
    feedback: Optional[str] = Field(None, description="Review feedback")
    suggested_for_context_file: bool = Field(
        default=False, 
        description="High-quality contribution for context file"
    )


class ContextFileData(BaseEntity):
    """Context file metadata and content."""
    file_name: str = Field(..., description="Context file name")
    version: str = Field(..., description="File version")
    last_updated: str = Field(..., description="Last update timestamp")
    sections: List[dict] = Field(default_factory=list, description="File sections")
    cultural_authority: AuthorityLevel = Field(default=AuthorityLevel.PRELIMINARY)
    review_status: str = Field(default="pending", description="Review status")


class ContextSection(BaseModel):
    """Section within a context file."""
    id: str = Field(..., description="Section ID")
    title: str = Field(..., description="Section title")
    content: str = Field(..., description="Section content")
    terms: List[dict] = Field(default_factory=list, description="Extracted terms")
    cultural_references: List[dict] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0, description="Extraction confidence")


class ExtractedTerm(BaseModel):
    """Term extracted from context files."""
    brij_term: str = Field(..., description="Brij term")
    hindi_translation: Optional[str] = Field(None, description="Hindi translation")
    english_translation: Optional[str] = Field(None, description="English translation")
    contextual_meaning: str = Field(..., description="Meaning in context")
    cultural_significance: Optional[str] = Field(None, description="Cultural importance")
    usage_notes: Optional[str] = Field(None, description="Usage guidelines")
    extraction_confidence: float = Field(ge=0.0, le=1.0, description="Extraction confidence")


class ContextFileUpdateSuggestion(BaseEntity):
    """Suggestion for context file updates."""
    suggested_by: str = Field(..., description="User who made suggestion")
    term_or_concept: str = Field(..., description="Term or concept to add")
    proposed_addition: str = Field(..., description="Proposed content addition")
    cultural_justification: str = Field(..., description="Cultural reasoning")
    community_support: int = Field(default=0, ge=0, description="Community upvotes")
    expert_review_needed: bool = Field(default=True, description="Needs expert review")
    priority: Priority = Field(default=Priority.MEDIUM)