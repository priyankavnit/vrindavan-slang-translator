"""Pytest configuration and fixtures for Brij Language Translator tests."""

import pytest
from hypothesis import settings, Verbosity
from typing import Generator, Any

# Configure Hypothesis for property-based testing
settings.register_profile("default", max_examples=100, verbosity=Verbosity.normal)
settings.register_profile("ci", max_examples=1000, verbosity=Verbosity.verbose)
settings.load_profile("default")


@pytest.fixture
def sample_brij_text() -> str:
    """Sample Brij text for testing."""
    return "राधे राधे"


@pytest.fixture
def sample_vocabulary_entry() -> dict:
    """Sample vocabulary entry for testing."""
    return {
        "id": "test-001",
        "brij_term": "राधे राधे",
        "hindi_translation": "राधे राधे (अभिवादन)",
        "english_translation": "Radhe Radhe (greeting)",
        "category": "everyday",
        "subcategory": "greetings",
        "verified": True,
        "confidence": 0.95,
        "needs_review": False
    }


@pytest.fixture
def sample_cultural_context() -> dict:
    """Sample cultural context for testing."""
    return {
        "spiritual_significance": "Traditional greeting in Vrindavan",
        "historical_background": "Ancient devotional greeting",
        "cultural_references": [],
        "appropriate_usage": [],
        "related_concepts": ["devotion", "greeting", "respect"],
        "source_file": "product.md",
        "confidence": 0.9
    }


@pytest.fixture
def sample_translation_result() -> dict:
    """Sample translation result for testing."""
    return {
        "original_text": "राधे राधे",
        "translations": {
            "hindi": {
                "text": "राधे राधे (अभिवादन)",
                "confidence": 0.95
            },
            "english": {
                "text": "Radhe Radhe (greeting)",
                "confidence": 0.95
            }
        },
        "cultural_context": [],
        "confidence": 0.95,
        "alternatives": []
    }


@pytest.fixture(scope="session")
def test_database_url() -> str:
    """Test database URL."""
    return "sqlite:///test_brij_translator.db"


@pytest.fixture
def mock_context_file_content() -> str:
    """Mock content for context file testing."""
    return """
    # Brij Language Context
    
    ## Greetings
    - राधे राधे: Traditional greeting meaning "Radhe Radhe"
    - जय श्री राधे: Devotional greeting meaning "Jai Shri Radhe"
    
    ## Cultural Significance
    These greetings are deeply rooted in the devotional tradition of Vrindavan.
    """