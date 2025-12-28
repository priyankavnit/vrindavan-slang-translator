"""Simple FastAPI application for Brij Language Translator."""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import asyncio
import json
from pathlib import Path
import logging

from ..translation.translation_system import TranslationSystem
from ..database.vocabulary_db import VocabularyDatabase
from ..vocabulary.vocabulary_loader import VocabularyLoader

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Request/Response models
class TranslateRequest(BaseModel):
    text: str
    source_language: Optional[str] = None  # auto-detect if not provided
    target_language: str  # "hindi", "english", or "brij"


class TranslationResponse(BaseModel):
    original_text: str
    translated_text: str
    source_language: str
    target_language: str
    confidence: float
    cultural_context: Optional[str] = None


class ReverseTranslateRequest(BaseModel):
    text: str
    source_language: str  # "hindi" or "english"


class BrijAlternative(BaseModel):
    text: str
    authenticity_score: float
    context_note: str


class ReverseTranslationResponse(BaseModel):
    original_text: str
    source_language: str
    brij_alternatives: List[BrijAlternative]
    cultural_guidance: List[str]
    confidence: float


class LanguageDetectionResponse(BaseModel):
    detected_language: str
    confidence: float
    mixed_content: bool


class VocabularyStats(BaseModel):
    total_terms: int
    by_category: Dict[str, int]
    verified_terms: int
    needs_review: int


class LoadVocabularyResponse(BaseModel):
    terms_loaded: int
    terms_skipped: int
    errors: List[str]
    categories_found: Optional[List[str]] = None


class AddSentenceRequest(BaseModel):
    brij_sentence: str
    hindi_translation: str
    english_translation: str
    cultural_context: Optional[str] = None
    usage_notes: Optional[str] = None
    contributor_name: Optional[str] = "Anonymous"


class AddSentenceResponse(BaseModel):
    success: bool
    message: str
    sentence_id: Optional[str] = None


# Global translation system and vocabulary loader instances
translation_system: Optional[TranslationSystem] = None
vocabulary_loader: Optional[VocabularyLoader] = None


async def get_translation_system() -> TranslationSystem:
    """Get or create the translation system instance."""
    global translation_system, vocabulary_loader
    if translation_system is None:
        # Initialize database and translation system
        db = VocabularyDatabase("brij_vocabulary.db")
        await db.initialize()
        translation_system = TranslationSystem(db)
        vocabulary_loader = VocabularyLoader(db)
    return translation_system


async def get_vocabulary_loader() -> VocabularyLoader:
    """Get or create the vocabulary loader instance."""
    await get_translation_system()  # Ensure system is initialized
    return vocabulary_loader


# Create FastAPI app
app = FastAPI(
    title="Brij Language Translator API",
    description="Simple API for translating between Brij, Hindi, and English",
    version="1.0.0"
)

# Mount static files for the web interface
static_path = Path(__file__).parent.parent.parent / "static"
static_path.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_path)), name="static")


@app.on_event("startup")
async def startup_event():
    """Initialize the application and preload vocabulary from product.md."""
    logger.info("🚀 Starting Brij Language Translator...")
    
    try:
        # Initialize the translation system (this creates the database)
        await get_translation_system()
        logger.info("✅ Translation system initialized")
        
        # Automatically load vocabulary from product.md
        product_md_path = Path("data/product.md")
        if product_md_path.exists():
            logger.info("📖 Loading vocabulary from product.md...")
            loader = await get_vocabulary_loader()
            result = await loader.load_from_product_md(str(product_md_path))
            
            logger.info(f"✅ Vocabulary loaded: {result['terms_loaded']} terms")
            if result['terms_skipped'] > 0:
                logger.warning(f"⚠️  Terms skipped: {result['terms_skipped']}")
            if result['errors']:
                logger.warning(f"⚠️  Errors: {len(result['errors'])}")
                for error in result['errors'][:3]:  # Log first 3 errors
                    logger.warning(f"   - {error}")
        else:
            logger.warning("⚠️  product.md file not found in data/ directory")
            logger.info("💡 Vocabulary can be loaded manually using the web interface")
        
        logger.info("🎉 Brij Language Translator is ready!")
        
    except Exception as e:
        logger.error(f"❌ Error during startup: {str(e)}")
        # Don't fail startup, just log the error


@app.get("/", response_class=HTMLResponse)
async def serve_web_interface():
    """Serve the main web interface."""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Brij Language Translator</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f5f5f5;
            }
            .container {
                background: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            h1 {
                color: #2c3e50;
                text-align: center;
                margin-bottom: 30px;
            }
            .translation-form {
                margin-bottom: 30px;
            }
            .form-group {
                margin-bottom: 20px;
            }
            label {
                display: block;
                margin-bottom: 5px;
                font-weight: bold;
                color: #34495e;
            }
            input, select, textarea {
                width: 100%;
                padding: 10px;
                border: 2px solid #ddd;
                border-radius: 5px;
                font-size: 16px;
                box-sizing: border-box;
            }
            textarea {
                height: 100px;
                resize: vertical;
            }
            button {
                background-color: #3498db;
                color: white;
                padding: 12px 24px;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                font-size: 16px;
                margin-right: 10px;
            }
            button:hover {
                background-color: #2980b9;
            }
            .result {
                margin-top: 20px;
                padding: 20px;
                background-color: #ecf0f1;
                border-radius: 5px;
                border-left: 4px solid #3498db;
            }
            .error {
                background-color: #fadbd8;
                border-left-color: #e74c3c;
            }
            .alternatives {
                margin-top: 15px;
            }
            .alternative {
                background: white;
                padding: 10px;
                margin: 5px 0;
                border-radius: 3px;
                border-left: 3px solid #f39c12;
            }
            .cultural-guidance {
                margin-top: 15px;
                font-style: italic;
                color: #7f8c8d;
            }
            .loading {
                display: none;
                text-align: center;
                color: #7f8c8d;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🕉️ Brij Language Translator</h1>
            
            <!-- Vocabulary Management Section -->
            <div class="vocabulary-section" style="margin-bottom: 30px; padding: 20px; background: #f8f9fa; border-radius: 5px;">
                <h2>📚 Vocabulary Management</h2>
                <div style="display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 15px;">
                    <button onclick="loadProductMd()" style="background: #27ae60; color: white; font-weight: bold;">Reload Product.md</button>
                    <button onclick="getVocabularyStats()">Show Stats</button>
                    <button onclick="getUserContributions()">User Contributions</button>
                    <button onclick="getSampleFormat()">Sample Format</button>
                </div>
                
                <div style="margin-bottom: 15px; padding: 10px; background: #e8f5e8; border-left: 4px solid #27ae60; border-radius: 3px;">
                    <strong>📖 Auto-loaded:</strong> Vocabulary is automatically loaded from <code>product.md</code> when the server starts. 
                    Use "Reload Product.md" to refresh vocabulary if the file has been updated.
                </div>
                
                <div id="vocabularyResult"></div>
            </div>
            
            <!-- User Contribution Section -->
            <div class="vocabulary-section" style="margin-bottom: 30px; padding: 20px; background: #f0f8ff; border-radius: 5px;">
                <h2>✍️ Add Your Sentence</h2>
                <p style="color: #666; margin-bottom: 15px;">Help expand the Brij vocabulary by contributing sentences! Your contributions will be reviewed before being added to the main vocabulary.</p>
                
                <div class="form-group">
                    <label for="brijSentence">Brij Sentence:</label>
                    <textarea id="brijSentence" placeholder="Enter the sentence in Brij language..." style="height: 60px;"></textarea>
                </div>
                
                <div class="form-group">
                    <label for="hindiTranslation">Hindi Translation:</label>
                    <textarea id="hindiTranslation" placeholder="Enter the Hindi translation..." style="height: 60px;"></textarea>
                </div>
                
                <div class="form-group">
                    <label for="englishTranslation">English Translation:</label>
                    <textarea id="englishTranslation" placeholder="Enter the English translation..." style="height: 60px;"></textarea>
                </div>
                
                <div class="form-group">
                    <label for="culturalContext">Cultural Context (Optional):</label>
                    <textarea id="culturalContext" placeholder="Explain the cultural or spiritual significance..." style="height: 60px;"></textarea>
                </div>
                
                <div class="form-group">
                    <label for="usageNotes">Usage Notes (Optional):</label>
                    <textarea id="usageNotes" placeholder="When and how is this sentence used..." style="height: 60px;"></textarea>
                </div>
                
                <div class="form-group">
                    <label for="contributorName">Your Name (Optional):</label>
                    <input type="text" id="contributorName" placeholder="Your name or leave blank for Anonymous" />
                </div>
                
                <button onclick="addUserSentence()" style="background: #3498db; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; font-weight: bold;">
                    Add Sentence
                </button>
                
                <div id="addSentenceResult"></div>
            </div>
            
            <div class="translation-form">
                <div class="form-group">
                    <label for="inputText">Enter text to translate:</label>
                    <textarea id="inputText" placeholder="Type your text here..."></textarea>
                </div>
                
                <div class="form-group">
                    <label for="translationType">Translation Type:</label>
                    <select id="translationType">
                        <option value="forward">Brij → Hindi/English</option>
                        <option value="reverse-hindi">Hindi → Brij</option>
                        <option value="reverse-english">English → Brij</option>
                    </select>
                </div>
                
                <div class="form-group" id="targetLanguageGroup">
                    <label for="targetLanguage">Target Language:</label>
                    <select id="targetLanguage">
                        <option value="hindi">Hindi</option>
                        <option value="english">English</option>
                    </select>
                </div>
                
                <button onclick="translateText()">Translate</button>
                <button onclick="detectLanguage()">Detect Language</button>
                <button onclick="clearAll()">Clear</button>
            </div>
            
            <div class="loading" id="loading">
                Translating...
            </div>
            
            <div id="result"></div>
        </div>

        <script>
            // Show/hide target language selection based on translation type
            document.getElementById('translationType').addEventListener('change', function() {
                const targetGroup = document.getElementById('targetLanguageGroup');
                if (this.value === 'forward') {
                    targetGroup.style.display = 'block';
                } else {
                    targetGroup.style.display = 'none';
                }
            });

            async function translateText() {
                const inputText = document.getElementById('inputText').value.trim();
                const translationType = document.getElementById('translationType').value;
                const targetLanguage = document.getElementById('targetLanguage').value;
                
                // Input validation
                if (!inputText) {
                    showError('Please enter some text to translate.');
                    return;
                }
                
                if (inputText.length > 1000) {
                    showError('Text is too long. Please limit to 1000 characters.');
                    return;
                }
                
                showLoading(true);
                
                try {
                    let response;
                    
                    if (translationType === 'forward') {
                        // Forward translation (Brij → Hindi/English)
                        response = await fetch('/api/translate', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                            },
                            body: JSON.stringify({
                                text: inputText,
                                target_language: targetLanguage
                            })
                        });
                    } else {
                        // Reverse translation (Hindi/English → Brij)
                        const sourceLanguage = translationType === 'reverse-hindi' ? 'hindi' : 'english';
                        response = await fetch('/api/translate/reverse', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                            },
                            body: JSON.stringify({
                                text: inputText,
                                source_language: sourceLanguage
                            })
                        });
                    }
                    
                    const data = await response.json();
                    
                    if (response.ok) {
                        if (translationType === 'forward') {
                            showForwardResult(data);
                        } else {
                            showReverseResult(data);
                        }
                    } else {
                        // Handle different error types
                        let errorMessage = data.detail || 'Translation failed';
                        
                        if (response.status === 400) {
                            // Client error - show user-friendly message
                            showError(errorMessage);
                        } else if (response.status === 404) {
                            // Translation not found
                            showError(errorMessage + ' You can help improve our database by contributing this term.');
                        } else {
                            // Server error
                            showError('Sorry, there was a problem with the translation service. Please try again in a moment.');
                        }
                    }
                } catch (error) {
                    if (error.name === 'TypeError' && error.message.includes('fetch')) {
                        showError('Unable to connect to the translation service. Please check your internet connection.');
                    } else {
                        showError('An unexpected error occurred. Please try again.');
                    }
                } finally {
                    showLoading(false);
                }
            }
            
            async function detectLanguage() {
                const inputText = document.getElementById('inputText').value.trim();
                
                // Input validation
                if (!inputText) {
                    showError('Please enter some text for language detection.');
                    return;
                }
                
                if (inputText.length > 1000) {
                    showError('Text is too long. Please limit to 1000 characters.');
                    return;
                }
                
                showLoading(true);
                
                try {
                    const response = await fetch('/api/detect-language', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ text: inputText })
                    });
                    
                    const data = await response.json();
                    
                    if (response.ok) {
                        showLanguageDetection(data);
                    } else {
                        let errorMessage = data.detail || 'Language detection failed';
                        
                        if (response.status === 400) {
                            showError(errorMessage);
                        } else {
                            showError('Sorry, there was a problem with language detection. Please try again in a moment.');
                        }
                    }
                } catch (error) {
                    if (error.name === 'TypeError' && error.message.includes('fetch')) {
                        showError('Unable to connect to the translation service. Please check your internet connection.');
                    } else {
                        showError('An unexpected error occurred during language detection. Please try again.');
                    }
                } finally {
                    showLoading(false);
                }
            }
            
            function showForwardResult(data) {
                const resultDiv = document.getElementById('result');
                resultDiv.className = 'result';
                resultDiv.innerHTML = `
                    <h3>Translation Result</h3>
                    <p><strong>Original (${data.source_language}):</strong> ${data.original_text}</p>
                    <p><strong>Translation (${data.target_language}):</strong> ${data.translated_text}</p>
                    <p><strong>Confidence:</strong> ${(data.confidence * 100).toFixed(1)}%</p>
                    ${data.cultural_context ? `<div class="cultural-guidance"><strong>Cultural Context:</strong> ${data.cultural_context}</div>` : ''}
                `;
            }
            
            function showReverseResult(data) {
                const resultDiv = document.getElementById('result');
                resultDiv.className = 'result';
                
                let alternativesHtml = '';
                if (data.brij_alternatives.length > 0) {
                    alternativesHtml = '<div class="alternatives"><h4>Brij Alternatives:</h4>';
                    data.brij_alternatives.forEach((alt, index) => {
                        alternativesHtml += `
                            <div class="alternative">
                                <strong>${index + 1}. ${alt.text}</strong>
                                <br><small>Authenticity: ${(alt.authenticity_score * 100).toFixed(1)}% | ${alt.context_note}</small>
                            </div>
                        `;
                    });
                    alternativesHtml += '</div>';
                } else {
                    alternativesHtml = '<p><em>No Brij alternatives found for this text.</em></p>';
                }
                
                let guidanceHtml = '';
                if (data.cultural_guidance.length > 0) {
                    guidanceHtml = '<div class="cultural-guidance"><h4>Cultural Guidance:</h4><ul>';
                    data.cultural_guidance.forEach(guidance => {
                        guidanceHtml += `<li>${guidance}</li>`;
                    });
                    guidanceHtml += '</ul></div>';
                }
                
                resultDiv.innerHTML = `
                    <h3>Reverse Translation Result</h3>
                    <p><strong>Original (${data.source_language}):</strong> ${data.original_text}</p>
                    <p><strong>Confidence:</strong> ${(data.confidence * 100).toFixed(1)}%</p>
                    ${alternativesHtml}
                    ${guidanceHtml}
                `;
            }
            
            function showLanguageDetection(data) {
                const resultDiv = document.getElementById('result');
                resultDiv.className = 'result';
                resultDiv.innerHTML = `
                    <h3>Language Detection Result</h3>
                    <p><strong>Detected Language:</strong> ${data.detected_language}</p>
                    <p><strong>Confidence:</strong> ${(data.confidence * 100).toFixed(1)}%</p>
                    <p><strong>Mixed Content:</strong> ${data.mixed_content ? 'Yes' : 'No'}</p>
                `;
            }
            
            function showError(message) {
                const resultDiv = document.getElementById('result');
                resultDiv.className = 'result error';
                resultDiv.innerHTML = `<h3>Error</h3><p>${message}</p>`;
            }
            
            function showLoading(show) {
                document.getElementById('loading').style.display = show ? 'block' : 'none';
            }
            
            function clearAll() {
                document.getElementById('inputText').value = '';
                document.getElementById('result').innerHTML = '';
            }

            // Vocabulary Management Functions
            async function loadProductMd() {
                showVocabularyLoading(true);
                
                try {
                    const response = await fetch('/api/vocabulary/load-product-md', {
                        method: 'POST'
                    });
                    
                    const data = await response.json();
                    
                    if (response.ok) {
                        showVocabularyResult(`
                            <h4>✅ Product.md Reloaded Successfully!</h4>
                            <p><strong>Terms Loaded:</strong> ${data.terms_loaded}</p>
                            <p><strong>Terms Skipped:</strong> ${data.terms_skipped}</p>
                            <p><strong>Categories Found:</strong> ${data.categories_found ? data.categories_found.join(', ') : 'None'}</p>
                            ${data.errors.length > 0 ? `<p><strong>Errors:</strong><br>${data.errors.join('<br>')}</p>` : ''}
                        `);
                    } else {
                        showVocabularyError(data.detail || 'Failed to reload product.md');
                    }
                } catch (error) {
                    showVocabularyError('Network error: ' + error.message);
                } finally {
                    showVocabularyLoading(false);
                }
            }
            
            function showUploadForm() {
                document.getElementById('uploadForm').style.display = 'block';
            }
            
            function hideUploadForm() {
                document.getElementById('uploadForm').style.display = 'none';
                document.getElementById('vocabularyFile').value = '';
            }
            
            async function uploadVocabularyFile() {
                const fileInput = document.getElementById('vocabularyFile');
                const file = fileInput.files[0];
                
                if (!file) {
                    showVocabularyError('Please select a JSON file to upload.');
                    return;
                }
                
                showVocabularyLoading(true);
                
                try {
                    const formData = new FormData();
                    formData.append('file', file);
                    
                    const response = await fetch('/api/vocabulary/upload-json', {
                        method: 'POST',
                        body: formData
                    });
                    
                    const data = await response.json();
                    
                    if (response.ok) {
                        showVocabularyResult(`
                            <h4>✅ Vocabulary Uploaded Successfully!</h4>
                            <p><strong>Terms Loaded:</strong> ${data.terms_loaded}</p>
                            <p><strong>Terms Skipped:</strong> ${data.terms_skipped}</p>
                            ${data.errors.length > 0 ? `<p><strong>Errors:</strong><br>${data.errors.join('<br>')}</p>` : ''}
                        `);
                        hideUploadForm();
                    } else {
                        showVocabularyError(data.detail || 'Failed to upload vocabulary');
                    }
                } catch (error) {
                    showVocabularyError('Network error: ' + error.message);
                } finally {
                    showVocabularyLoading(false);
                }
            }
            
            async function getVocabularyStats() {
                showVocabularyLoading(true);
                
                try {
                    const response = await fetch('/api/vocabulary/stats');
                    const data = await response.json();
                    
                    if (response.ok) {
                        let categoryStats = '';
                        for (const [category, count] of Object.entries(data.by_category)) {
                            if (count > 0) {
                                categoryStats += `<li><strong>${category}:</strong> ${count} terms</li>`;
                            }
                        }
                        
                        showVocabularyResult(`
                            <h4>📊 Vocabulary Statistics</h4>
                            <p><strong>Total Terms:</strong> ${data.total_terms}</p>
                            <p><strong>Verified Terms:</strong> ${data.verified_terms}</p>
                            <p><strong>Needs Review:</strong> ${data.needs_review}</p>
                            <p><strong>By Category:</strong></p>
                            <ul>${categoryStats || '<li>No terms loaded yet</li>'}</ul>
                        `);
                    } else {
                        showVocabularyError(data.detail || 'Failed to get vocabulary stats');
                    }
                } catch (error) {
                    showVocabularyError('Network error: ' + error.message);
                } finally {
                    showVocabularyLoading(false);
                }
            }
            
            async function getSampleFormat() {
                try {
                    const response = await fetch('/api/vocabulary/sample-format');
                    const data = await response.json();
                    
                    if (response.ok) {
                        showVocabularyResult(`
                            <h4>📝 Sample JSON Format</h4>
                            <p><strong>Instructions:</strong></p>
                            <ul>
                                ${data.instructions.notes.map(note => `<li>${note}</li>`).join('')}
                            </ul>
                            <p><strong>Required Fields:</strong> ${data.instructions.required_fields.join(', ')}</p>
                            <p><strong>Available Categories:</strong> ${data.instructions.categories.join(', ')}</p>
                            <p><strong>Sample Format:</strong></p>
                            <pre style="background: #f4f4f4; padding: 10px; border-radius: 3px; overflow-x: auto; font-size: 12px;">${JSON.stringify(data.sample_format, null, 2)}</pre>
                        `);
                    } else {
                        showVocabularyError('Failed to get sample format');
                    }
                } catch (error) {
                    showVocabularyError('Network error: ' + error.message);
                }
            }
            
            function showVocabularyResult(html) {
                const resultDiv = document.getElementById('vocabularyResult');
                resultDiv.className = 'result';
                resultDiv.innerHTML = html;
            }
            
            function showVocabularyError(message) {
                const resultDiv = document.getElementById('vocabularyResult');
                resultDiv.className = 'result error';
                resultDiv.innerHTML = `<h4>Error</h4><p>${message}</p>`;
            }
            
            function showVocabularyLoading(show) {
                const resultDiv = document.getElementById('vocabularyResult');
                if (show) {
                    resultDiv.className = 'result';
                    resultDiv.innerHTML = '<p>Loading...</p>';
                }
            }
            
            // User Sentence Functions
            async function addUserSentence() {
                const brijSentence = document.getElementById('brijSentence').value.trim();
                const hindiTranslation = document.getElementById('hindiTranslation').value.trim();
                const englishTranslation = document.getElementById('englishTranslation').value.trim();
                const culturalContext = document.getElementById('culturalContext').value.trim();
                const usageNotes = document.getElementById('usageNotes').value.trim();
                const contributorName = document.getElementById('contributorName').value.trim();
                
                // Validate required fields
                if (!brijSentence || !hindiTranslation || !englishTranslation) {
                    showAddSentenceError('Please fill in all required fields (Brij sentence, Hindi translation, and English translation).');
                    return;
                }
                
                showAddSentenceLoading(true);
                
                try {
                    const response = await fetch('/api/vocabulary/add-sentence', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify({
                            brij_sentence: brijSentence,
                            hindi_translation: hindiTranslation,
                            english_translation: englishTranslation,
                            cultural_context: culturalContext || null,
                            usage_notes: usageNotes || null,
                            contributor_name: contributorName || 'Anonymous'
                        })
                    });
                    
                    const data = await response.json();
                    
                    if (response.ok) {
                        showAddSentenceResult(`
                            <h4>✅ Sentence Added Successfully!</h4>
                            <p>${data.message}</p>
                            <p><strong>Sentence ID:</strong> ${data.sentence_id}</p>
                        `);
                        
                        // Clear the form
                        document.getElementById('brijSentence').value = '';
                        document.getElementById('hindiTranslation').value = '';
                        document.getElementById('englishTranslation').value = '';
                        document.getElementById('culturalContext').value = '';
                        document.getElementById('usageNotes').value = '';
                        document.getElementById('contributorName').value = '';
                    } else {
                        showAddSentenceError(data.detail || 'Failed to add sentence');
                    }
                } catch (error) {
                    showAddSentenceError('Network error: ' + error.message);
                } finally {
                    showAddSentenceLoading(false);
                }
            }
            
            function showAddSentenceResult(html) {
                const resultDiv = document.getElementById('addSentenceResult');
                resultDiv.className = 'result';
                resultDiv.innerHTML = html;
            }
            
            function showAddSentenceError(message) {
                const resultDiv = document.getElementById('addSentenceResult');
                resultDiv.className = 'result error';
                resultDiv.innerHTML = `<h4>Error</h4><p>${message}</p>`;
            }
            
            function showAddSentenceLoading(show) {
                const resultDiv = document.getElementById('addSentenceResult');
                if (show) {
                    resultDiv.className = 'result';
                    resultDiv.innerHTML = '<p>Adding sentence...</p>';
                }
            }
            
            async function getUserContributions() {
                showVocabularyLoading(true);
                
                try {
                    const response = await fetch('/api/vocabulary/user-contributions');
                    const data = await response.json();
                    
                    if (response.ok) {
                        showVocabularyResult(`
                            <h4>📝 User Contributions</h4>
                            <p>${data.message}</p>
                            <p><strong>Note:</strong> ${data.note}</p>
                            <p><strong>Review Process:</strong> ${data.review_process}</p>
                        `);
                    } else {
                        showVocabularyError(data.detail || 'Failed to get user contributions');
                    }
                } catch (error) {
                    showVocabularyError('Network error: ' + error.message);
                } finally {
                    showVocabularyLoading(false);
                }
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.post("/api/translate", response_model=TranslationResponse)
async def translate_text(request: TranslateRequest):
    """Translate Brij text to Hindi or English."""
    try:
        # Validate input
        if not request.text or not request.text.strip():
            raise HTTPException(status_code=400, detail="Please provide text to translate.")
        
        if len(request.text) > 1000:
            raise HTTPException(status_code=400, detail="Text is too long. Please limit to 1000 characters.")
        
        system = await get_translation_system()
        
        # Auto-detect source language if not provided
        if request.source_language is None:
            detection = await system.detect_language(request.text)
            source_language = detection.detected_language
            
            # Handle unknown language detection
            if source_language == "unknown":
                raise HTTPException(
                    status_code=400, 
                    detail="Could not detect the language of your text. Please check your input or specify the source language."
                )
        else:
            source_language = request.source_language
        
        # Validate target language
        if request.target_language not in ["hindi", "english"]:
            raise HTTPException(status_code=400, detail="Invalid target language. Use 'hindi' or 'english'.")
        
        # Perform translation based on target language
        if request.target_language == "hindi":
            result = await system.translate_to_hindi(request.text)
            translated_text = result.translations["hindi"].text
        else:  # english
            result = await system.translate_to_english(request.text)
            translated_text = result.translations["english"].text
        
        # Handle translation not found
        if result.confidence == 0.0 or "Translation not found" in translated_text:
            raise HTTPException(
                status_code=404, 
                detail=f"Translation not found for '{request.text}'. This term may not be in our vocabulary database."
            )
        
        # Extract cultural context
        cultural_context = None
        if result.cultural_context:
            cultural_context = result.cultural_context[0].spiritual_significance
        
        return TranslationResponse(
            original_text=request.text,
            translated_text=translated_text,
            source_language=source_language,
            target_language=request.target_language,
            confidence=result.confidence,
            cultural_context=cultural_context
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Log the error and return a generic error message
        print(f"Translation error: {str(e)}")
        raise HTTPException(status_code=500, detail="An error occurred during translation. Please try again.")


@app.post("/api/translate/reverse", response_model=ReverseTranslationResponse)
async def reverse_translate(request: ReverseTranslateRequest):
    """Translate Hindi or English text to Brij alternatives."""
    try:
        # Validate input
        if not request.text or not request.text.strip():
            raise HTTPException(status_code=400, detail="Please provide text to translate.")
        
        if len(request.text) > 1000:
            raise HTTPException(status_code=400, detail="Text is too long. Please limit to 1000 characters.")
        
        # Validate source language
        if request.source_language not in ["hindi", "english"]:
            raise HTTPException(status_code=400, detail="Invalid source language. Use 'hindi' or 'english'.")
        
        system = await get_translation_system()
        
        # Perform reverse translation
        if request.source_language == "hindi":
            result = await system.translate_from_hindi(request.text)
        else:  # english
            result = await system.translate_from_english(request.text)
        
        # Convert alternatives to response format
        alternatives = [
            BrijAlternative(
                text=alt.translation.text,
                authenticity_score=alt.authenticity_score,
                context_note=alt.context_note
            )
            for alt in result.brij_expressions
        ]
        
        # Provide helpful message if no alternatives found
        if not alternatives:
            cultural_guidance = result.cultural_guidance or [
                f"No Brij alternatives found for '{request.text}'.",
                "This may be a modern term or regional expression not yet in our vocabulary database."
            ]
        else:
            cultural_guidance = result.cultural_guidance
        
        return ReverseTranslationResponse(
            original_text=request.text,
            source_language=request.source_language,
            brij_alternatives=alternatives,
            cultural_guidance=cultural_guidance,
            confidence=result.confidence
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Log the error and return a generic error message
        print(f"Reverse translation error: {str(e)}")
        raise HTTPException(status_code=500, detail="An error occurred during reverse translation. Please try again.")


@app.post("/api/detect-language", response_model=LanguageDetectionResponse)
async def detect_language_endpoint(request: dict):
    """Detect the language of input text."""
    try:
        text = request.get("text", "")
        
        # Validate input
        if not text or not text.strip():
            raise HTTPException(status_code=400, detail="Please provide text for language detection.")
        
        if len(text) > 1000:
            raise HTTPException(status_code=400, detail="Text is too long. Please limit to 1000 characters.")
        
        system = await get_translation_system()
        result = await system.detect_language(text)
        
        return LanguageDetectionResponse(
            detected_language=result.detected_language,
            confidence=result.confidence,
            mixed_content=result.mixed_content
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Log the error and return a generic error message
        print(f"Language detection error: {str(e)}")
        raise HTTPException(status_code=500, detail="An error occurred during language detection. Please try again.")


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "message": "Brij Language Translator API is running"}


# Vocabulary Management Endpoints

@app.get("/api/vocabulary/stats", response_model=VocabularyStats)
async def get_vocabulary_stats():
    """Get vocabulary database statistics."""
    try:
        loader = await get_vocabulary_loader()
        stats = await loader.get_vocabulary_stats()
        
        return VocabularyStats(
            total_terms=stats["total_terms"],
            by_category=stats["by_category"],
            verified_terms=stats["verified_terms"],
            needs_review=stats["needs_review"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting vocabulary stats: {str(e)}")


@app.post("/api/vocabulary/load-product-md", response_model=LoadVocabularyResponse)
async def load_vocabulary_from_product_md():
    """Load vocabulary from the product.md file."""
    try:
        loader = await get_vocabulary_loader()
        
        # Look for product.md in the data directory
        product_md_path = Path("data/product.md")
        if not product_md_path.exists():
            raise HTTPException(status_code=404, detail="product.md file not found in data/ directory")
        
        result = await loader.load_from_product_md(str(product_md_path))
        
        return LoadVocabularyResponse(
            terms_loaded=result["terms_loaded"],
            terms_skipped=result["terms_skipped"],
            errors=result["errors"],
            categories_found=result.get("categories_found", [])
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading vocabulary: {str(e)}")


@app.post("/api/vocabulary/add-sentence", response_model=AddSentenceResponse)
async def add_user_sentence(request: AddSentenceRequest):
    """Add a user-contributed sentence to the vocabulary database."""
    try:
        from uuid import uuid4
        from datetime import datetime
        from ..models.vocabulary import VocabularyEntry
        from ..models.base import VocabularyCategory
        from ..models.translation import CulturalContext
        
        # Get the translation system to access the database
        system = await get_translation_system()
        
        # Create cultural context from user input
        cultural_context = CulturalContext(
            spiritual_significance=request.cultural_context,
            historical_background=f"User-contributed sentence by {request.contributor_name}",
            cultural_references=[],
            appropriate_usage=[],  # Empty list for now
            related_concepts=["user_contributed"],
            source_file="user_input",
            confidence=0.7  # Lower confidence for user contributions
        )
        
        # Create vocabulary entry
        entry = VocabularyEntry(
            id=str(uuid4()),
            brij_term=request.brij_sentence,
            hindi_translation=request.hindi_translation,
            english_translation=request.english_translation,
            category=VocabularyCategory.CULTURAL,  # Default to cultural for user sentences
            subcategory="user_sentences",
            pronunciation=None,
            cultural_context=cultural_context,
            examples=[],
            tags=["user_contributed", "sentence"],
            contributor=request.contributor_name or "Anonymous",
            verified=False,  # User contributions need review
            source_file="user_input",
            confidence=0.7,
            needs_review=True,  # Always mark user contributions for review
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        # Add to database
        await system.vocabulary_db.add_term(entry)
        
        return AddSentenceResponse(
            success=True,
            message=f"Sentence added successfully! It will be reviewed before being verified.",
            sentence_id=entry.id
        )
        
    except Exception as e:
        logger.error(f"Error adding user sentence: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error adding sentence: {str(e)}")


@app.get("/api/vocabulary/user-contributions")
async def get_user_contributions():
    """Get user-contributed sentences that need review."""
    try:
        system = await get_translation_system()
        
        # Get all user-contributed terms that need review
        # This would require adding a method to the database to filter by contributor and needs_review
        # For now, we'll return a simple response
        return {
            "message": "User contributions feature is active",
            "note": "User-contributed sentences are stored with needs_review=True and can be accessed through the database",
            "review_process": "Administrators can review and verify user contributions through the database"
        }
        
    except Exception as e:
        logger.error(f"Error getting user contributions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving user contributions: {str(e)}")


@app.get("/api/vocabulary/sample-format")
async def get_sample_vocabulary_format():
    """Get information about vocabulary format from product.md."""
    return {
        "message": "Vocabulary is loaded exclusively from product.md file",
        "product_md_location": "data/product.md",
        "sample_entry_format": {
            "brij_term": "राधे",
            "hindi_translation": "राधा",
            "english_translation": "Radha",
            "cultural_context": "The beloved of Lord Krishna, representing divine love and devotion",
            "spiritual_significance": "Represents the soul's longing for the divine",
            "usage": "Often called out in devotional songs and prayers"
        },
        "notes": [
            "All vocabulary is sourced from the comprehensive product.md documentation",
            "Cultural context and spiritual significance are preserved from product.md",
            "Use the 'Load Product.md' button to load vocabulary from the documentation"
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)