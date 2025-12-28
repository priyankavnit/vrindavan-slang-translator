# Brij Language Translator API

A simple REST API for translating between Brij, Hindi, and English languages.

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install fastapi uvicorn
   ```

2. **Start the API server:**
   ```bash
   python3 run_api.py
   ```

3. **Access the application:**
   - **Web Interface:** http://localhost:8000
   - **API Documentation:** http://localhost:8000/docs
   - **Health Check:** http://localhost:8000/api/health

## API Endpoints

### 1. Forward Translation (Brij → Hindi/English)
```
POST /api/translate
```

**Request:**
```json
{
  "text": "राधे",
  "target_language": "hindi"
}
```

**Response:**
```json
{
  "original_text": "राधे",
  "translated_text": "राधा जी",
  "source_language": "brij",
  "target_language": "hindi",
  "confidence": 0.9,
  "cultural_context": "Divine consort of Krishna"
}
```

### 2. Reverse Translation (Hindi/English → Brij)
```
POST /api/translate/reverse
```

**Request:**
```json
{
  "text": "राधा जी",
  "source_language": "hindi"
}
```

**Response:**
```json
{
  "original_text": "राधा जी",
  "source_language": "hindi",
  "brij_alternatives": [
    {
      "text": "राधे",
      "authenticity_score": 0.95,
      "context_note": "devotional/spiritual context; verified authentic"
    }
  ],
  "cultural_guidance": [
    "This expression has devotional significance. Use with respect in spiritual contexts."
  ],
  "confidence": 0.9
}
```

### 3. Language Detection
```
POST /api/detect-language
```

**Request:**
```json
{
  "text": "राधे कृष्ण"
}
```

**Response:**
```json
{
  "detected_language": "brij",
  "confidence": 0.95,
  "mixed_content": false
}
```

### 4. Health Check
```
GET /api/health
```

**Response:**
```json
{
  "status": "healthy",
  "message": "Brij Language Translator API is running"
}
```

## Web Interface Features

The web interface at http://localhost:8000 provides:

- **Simple Translation Form:** Easy-to-use interface for all translation types
- **Language Detection:** Automatic detection of input language
- **Cultural Guidance:** Contextual information about translations
- **Error Handling:** User-friendly error messages
- **Responsive Design:** Works on desktop and mobile devices

## Error Handling

The API provides comprehensive error handling:

- **400 Bad Request:** Invalid input (empty text, unsupported language, text too long)
- **404 Not Found:** Translation not available in vocabulary database
- **500 Internal Server Error:** Server-side processing errors

All errors return a JSON response with a `detail` field containing a user-friendly error message.

## Input Validation

- **Text Length:** Maximum 1000 characters
- **Supported Languages:** 
  - Source: brij, hindi, english (auto-detected if not specified)
  - Target: hindi, english (for forward translation)
- **Empty Input:** Properly handled with appropriate error messages

## Development

The API is built with:
- **FastAPI:** Modern, fast web framework for building APIs
- **Pydantic:** Data validation using Python type annotations
- **Uvicorn:** ASGI server for running the application

For development with auto-reload:
```bash
python3 run_api.py
```

The server will automatically restart when you make changes to the code.