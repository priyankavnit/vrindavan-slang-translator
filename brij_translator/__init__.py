"""
Brij Language Translator

A comprehensive translation system for Brij language expressions
with cultural context preservation and community contributions.
"""

__version__ = "1.0.0"
__author__ = "Brij Translator Team"

# Import main components for easy access
from .config import settings
from .models.base import VocabularyCategory, ContextType
from .core.interfaces import (
    TranslationSystemInterface,
    CulturalContextEngineInterface,
    VocabularyDatabaseInterface,
    AudioProcessingInterface
)

__all__ = [
    "settings",
    "VocabularyCategory",
    "ContextType", 
    "TranslationSystemInterface",
    "CulturalContextEngineInterface",
    "VocabularyDatabaseInterface",
    "AudioProcessingInterface"
]