"""Core interfaces for the Brij Language Translator system."""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any

from ..models.translation import (
    TranslationResult, BrijTranslationResult, LanguageDetection,
    CulturalContext
)
from ..models.vocabulary import (
    VocabularyEntry, SearchFilters, LoadResult, ContextualVocabulary
)
from ..models.audio import (
    AudioData, PhoneticGuide, PronunciationScore, SyllableData
)
from ..models.community import (
    UserContribution, ContextFileData, ContextFileUpdateSuggestion
)
from ..models.base import VocabularyCategory, ContextType


class TranslationSystemInterface(ABC):
    """Interface for the core translation system."""
    
    @abstractmethod
    async def translate_to_hindi(
        self, 
        brij_text: str, 
        context: Optional[Dict[str, Any]] = None
    ) -> TranslationResult:
        """Translate Brij text to Hindi with cultural context."""
        pass
    
    @abstractmethod
    async def translate_to_english(
        self, 
        brij_text: str, 
        context: Optional[Dict[str, Any]] = None
    ) -> TranslationResult:
        """Translate Brij text to English with cultural context."""
        pass
    
    @abstractmethod
    async def translate_from_hindi(self, hindi_text: str) -> BrijTranslationResult:
        """Translate Hindi text to appropriate Brij expressions."""
        pass
    
    @abstractmethod
    async def translate_from_english(self, english_text: str) -> BrijTranslationResult:
        """Translate English text to appropriate Brij expressions."""
        pass
    
    @abstractmethod
    async def detect_language(self, text: str) -> LanguageDetection:
        """Detect the language of input text."""
        pass


class CulturalContextEngineInterface(ABC):
    """Interface for cultural context processing."""
    
    @abstractmethod
    async def get_context(
        self, 
        expression: str, 
        category: ContextType
    ) -> CulturalContext:
        """Get cultural context for an expression."""
        pass
    
    @abstractmethod
    async def enrich_translation(
        self, 
        translation: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Enrich translation with cultural context."""
        pass
    
    @abstractmethod
    async def validate_cultural_appropriateness(
        self, 
        text: str, 
        context: str
    ) -> Dict[str, Any]:
        """Validate cultural appropriateness of text."""
        pass
    
    @abstractmethod
    async def get_usage_guidelines(self, expression: str) -> List[Dict[str, Any]]:
        """Get usage guidelines for an expression."""
        pass
    
    @abstractmethod
    async def load_context_from_file(self, file_path: str) -> None:
        """Load cultural context from a file."""
        pass
    
    @abstractmethod
    async def update_context_database(self, context_data: Dict[str, Any]) -> None:
        """Update the context database."""
        pass


class VocabularyDatabaseInterface(ABC):
    """Interface for vocabulary database operations."""
    
    @abstractmethod
    async def search_terms(
        self, 
        query: str, 
        filters: SearchFilters
    ) -> List[VocabularyEntry]:
        """Search for vocabulary terms."""
        pass
    
    @abstractmethod
    async def get_terms_by_category(
        self, 
        category: VocabularyCategory
    ) -> List[VocabularyEntry]:
        """Get terms by category."""
        pass
    
    @abstractmethod
    async def add_term(self, entry: VocabularyEntry) -> None:
        """Add a new vocabulary term."""
        pass
    
    @abstractmethod
    async def update_term(self, term_id: str, updates: Dict[str, Any]) -> None:
        """Update an existing vocabulary term."""
        pass
    
    @abstractmethod
    async def get_related_terms(self, term_id: str) -> List[VocabularyEntry]:
        """Get terms related to a given term."""
        pass
    
    @abstractmethod
    async def load_from_context_file(self, file_path: str) -> LoadResult:
        """Load vocabulary from a context file."""
        pass
    
    @abstractmethod
    async def flag_unknown_term(self, term: str, context: str) -> None:
        """Flag an unknown term for review."""
        pass


class AudioProcessingInterface(ABC):
    """Interface for audio processing operations."""
    
    @abstractmethod
    async def generate_pronunciation(self, text: str) -> AudioData:
        """Generate pronunciation audio for text."""
        pass
    
    @abstractmethod
    async def get_phonetic_guide(
        self, 
        text: str, 
        script: str
    ) -> PhoneticGuide:
        """Get phonetic guide for text in specified script."""
        pass
    
    @abstractmethod
    async def validate_pronunciation(
        self, 
        user_audio: AudioData, 
        reference: AudioData
    ) -> PronunciationScore:
        """Validate user pronunciation against reference."""
        pass
    
    @abstractmethod
    async def get_syllable_breakdown(self, text: str) -> SyllableData:
        """Get syllable breakdown for text."""
        pass


class CommunityContributionInterface(ABC):
    """Interface for community contribution management."""
    
    @abstractmethod
    async def submit_contribution(self, contribution: UserContribution) -> str:
        """Submit a community contribution."""
        pass
    
    @abstractmethod
    async def moderate_contribution(
        self, 
        contribution_id: str, 
        decision: str, 
        feedback: Optional[str] = None
    ) -> None:
        """Moderate a community contribution."""
        pass
    
    @abstractmethod
    async def get_pending_contributions(self) -> List[UserContribution]:
        """Get contributions pending moderation."""
        pass
    
    @abstractmethod
    async def suggest_context_file_update(
        self, 
        suggestion: ContextFileUpdateSuggestion
    ) -> str:
        """Suggest an update to context files."""
        pass


class OfflineCacheInterface(ABC):
    """Interface for offline functionality."""
    
    @abstractmethod
    async def cache_essential_vocabulary(self) -> None:
        """Cache essential vocabulary for offline use."""
        pass
    
    @abstractmethod
    async def is_offline_mode(self) -> bool:
        """Check if system is in offline mode."""
        pass
    
    @abstractmethod
    async def sync_when_online(self) -> None:
        """Synchronize data when connectivity is restored."""
        pass
    
    @abstractmethod
    async def get_cached_translation(self, text: str) -> Optional[TranslationResult]:
        """Get cached translation if available."""
        pass