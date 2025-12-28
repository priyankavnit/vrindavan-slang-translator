# Design Document: Culturally-Aware Brij Language Translator

## Overview

The Brij Language Translator is a culturally-aware translation system that converts Brij language words and phrases to Hindi and English, and vice versa. The system focuses on providing not just literal translations but also deep cultural, spiritual, and emotional context that makes Brij language unique.

The design prioritizes cultural accuracy and contextual understanding, using exclusively the product.md documentation file as its training source to ensure comprehensive cultural context is preserved alongside literal translations.

**Key Design Principle**: The system uses only the product.md file for vocabulary training, ensuring all translations include rich cultural context, spiritual significance, and appropriate usage guidelines.

## Architecture

The system follows a culturally-aware 3-layer architecture:

```mermaid
graph TB
    UI[User Interface]
    TRANSLATOR[Cultural Translation Engine]
    VOCAB[Product.md Vocabulary Database]
    PRODUCT[Product.md Documentation]
    
    UI --> TRANSLATOR
    TRANSLATOR --> VOCAB
    VOCAB --> PRODUCT
```

### Core Components

1. **Cultural Translation Engine**: Handles bidirectional translation between Brij ↔ Hindi ↔ English with cultural context
2. **Product.md Vocabulary Database**: Loads and manages vocabulary exclusively from product.md documentation
3. **User Interface**: Clean input/output interface with cultural context display
4. **Product.md Parser**: Extracts vocabulary, translations, and cultural context from product.md

## Components and Interfaces

### Cultural Translation Engine

**Primary Interface:**
```python
class CulturalTranslator:
    def translate_brij_to_hindi(self, brij_text: str) -> TranslationResult:
        """Translate Brij text to Hindi with cultural context."""
        pass
    
    def translate_brij_to_english(self, brij_text: str) -> TranslationResult:
        """Translate Brij text to English with cultural context."""
        pass
    
    def translate_hindi_to_brij(self, hindi_text: str) -> TranslationResult:
        """Translate Hindi text to Brij with cultural guidance."""
        pass
    
    def translate_english_to_brij(self, english_text: str) -> TranslationResult:
        """Translate English text to Brij with cultural guidance."""
        pass
```

**Key Responsibilities:**
- Process input text and return translated output with cultural context
- Handle word and phrase translation with spiritual significance
- Support bidirectional translation with cultural appropriateness
- Provide usage guidelines and cultural warnings when applicable

### Product.md Vocabulary Database

**Primary Interface:**
```python
class ProductMdVocabularyDB:
    def load_from_product_md(self, file_path: str) -> None:
        """Load all vocabulary exclusively from product.md file."""
        pass
    
    def get_brij_translation(self, brij_word: str) -> CulturalTranslationEntry:
        """Get translation with full cultural context."""
        pass
    
    def get_reverse_translation(self, word: str, source_lang: str) -> List[CulturalTranslationEntry]:
        """Get Brij translations with cultural appropriateness."""
        pass
    
    def get_cultural_context(self, brij_word: str) -> CulturalContext:
        """Get detailed cultural context for a term."""
        pass
```

**Key Responsibilities:**
- Parse and load vocabulary exclusively from product.md
- Store translations with cultural context, spiritual significance, and usage guidelines
- Provide fast lookup with cultural information
- Maintain cultural categories and subcategories from product.md structure

## Data Models

### Cultural Translation Entry

```python
class CulturalTranslationEntry:
    brij_term: str
    hindi_translation: str
    english_translation: str
    cultural_context: CulturalContext
    category: str  # devotional, cultural, tourism, etc.
    subcategory: str
    tags: List[str]
    spiritual_significance: Optional[str]
    usage_guidelines: Optional[str]
    source_section: str  # section from product.md
```

### Cultural Context

```python
class CulturalContext:
    spiritual_significance: Optional[str]
    historical_background: Optional[str]
    usage_examples: List[str]
    cultural_warnings: List[str]
    related_concepts: List[str]
    appropriate_contexts: List[str]
```

### Translation Result with Context

```python
class TranslationResult:
    original_text: str
    translated_text: str
    source_language: str
    target_language: str
    cultural_context: Optional[CulturalContext]
    confidence: float
    cultural_notes: List[str]
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do.*

### Property 1: Product.md Vocabulary Loading
*For any* valid product.md file, the system should successfully parse and load all vocabulary entries with their cultural context.
**Validates: Requirements 4.1, 4.2**

### Property 2: Cultural Context Preservation
*For any* Brij term loaded from product.md, the system should preserve and return the associated cultural context, spiritual significance, and usage guidelines.
**Validates: Requirements 5.1, 5.2, 5.3**

### Property 3: Accurate Translation with Context
*For any* Brij word in the product.md vocabulary, the system should return accurate Hindi and English translations along with cultural context.
**Validates: Requirements 1.1, 1.2, 1.3**

### Property 4: Reverse Translation with Cultural Appropriateness
*For any* Hindi or English word that has a Brij equivalent in product.md, the system should return the correct Brij translation with cultural guidance.
**Validates: Requirements 2.1, 2.2**

### Property 5: Product.md Round-trip Consistency
*For any* vocabulary entry in product.md, parsing and re-extracting the entry should preserve all cultural information and translations.
**Validates: Requirements 4.3, 4.5**

## Error Handling

Culturally-aware error handling for various scenarios:

### Translation Errors
- **Unknown Words**: Return "Translation not found in product.md vocabulary" message
- **Empty Input**: Return "Please enter text to translate" message
- **Invalid Characters**: Clean input and attempt translation
- **Cultural Context Missing**: Provide translation with note about limited context

### Product.md Loading Errors
- **File Not Found**: Clear error message directing to product.md location
- **Parse Errors**: Detailed error messages about which sections failed to parse
- **Missing Required Fields**: Warnings about incomplete vocabulary entries

### Cultural Appropriateness Warnings
- **Sacred Terms**: Display appropriate reverence warnings
- **Context-Sensitive Terms**: Show usage guidelines and cultural notes
- **Behavioral Guidance**: Include cultural warnings from product.md when relevant

## Testing Strategy

### Unit Testing Focus
- Test product.md parsing for all vocabulary sections
- Test cultural context extraction and preservation
- Test translation accuracy with known product.md entries
- Test error conditions (empty input, unknown words, missing product.md)
- Test all translation directions with cultural context (Brij↔Hindi, Brij↔English, Hindi↔Brij, English↔Brij)

### Property-Based Testing Configuration
- **Testing Framework**: Use Hypothesis (Python) for property-based testing
- **Test Iterations**: Minimum 100 iterations per property test
- Each property test must reference its corresponding design document property
- Focus on product.md vocabulary consistency and cultural context preservation

### Test Tagging Format
```
**Feature: brij-language-translator, Property {number}: {property_text}**
```

### Cultural Context Testing
- Verify spiritual significance is preserved and displayed
- Test usage guidelines are correctly associated with terms
- Validate cultural warnings are shown for appropriate terms
- Ensure behavioral guidance is properly categorized and accessible