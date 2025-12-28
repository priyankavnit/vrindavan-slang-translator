"""Vocabulary database implementation with SQLite backend."""

import sqlite3
import json
import asyncio
from typing import List, Optional, Dict, Any
from pathlib import Path
from contextlib import asynccontextmanager

from ..models.vocabulary import (
    VocabularyEntry, SearchFilters, LoadResult, UnknownTermFlag,
    ContextualVocabulary
)
from ..models.base import VocabularyCategory, ContextType
from ..core.interfaces import VocabularyDatabaseInterface


class VocabularyDatabase(VocabularyDatabaseInterface):
    """SQLite-based vocabulary database implementation."""
    
    def __init__(self, db_path: str = "brij_vocabulary.db"):
        """Initialize the vocabulary database.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
        self._connection_pool = {}
        
    async def initialize(self) -> None:
        """Initialize the database schema."""
        await self._execute_schema_creation()
        await self._create_indexes()
    
    async def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection for the current thread."""
        thread_id = asyncio.current_task()
        if thread_id not in self._connection_pool:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            self._connection_pool[thread_id] = conn
        return self._connection_pool[thread_id]
    
    async def _execute_schema_creation(self) -> None:
        """Create database tables."""
        conn = await self._get_connection()
        
        # Main vocabulary entries table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS vocabulary_entries (
                id TEXT PRIMARY KEY,
                brij_term TEXT NOT NULL,
                hindi_translation TEXT NOT NULL,
                english_translation TEXT NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT NOT NULL,
                pronunciation_data TEXT,
                cultural_context_data TEXT,
                examples_data TEXT,
                tags_data TEXT,
                contributor TEXT,
                verified BOOLEAN DEFAULT FALSE,
                source_file TEXT,
                confidence REAL DEFAULT 0.5,
                needs_review BOOLEAN DEFAULT FALSE,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        
        # Unknown terms flagging table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS unknown_terms (
                id TEXT PRIMARY KEY,
                term TEXT NOT NULL,
                context TEXT NOT NULL,
                user_query TEXT NOT NULL,
                frequency INTEGER DEFAULT 1,
                priority TEXT DEFAULT 'medium',
                suggested_for_context_file BOOLEAN DEFAULT FALSE,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        
        # Contextual vocabulary collections table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS contextual_vocabulary (
                id TEXT PRIMARY KEY,
                context_type TEXT NOT NULL,
                context_name TEXT NOT NULL,
                description TEXT NOT NULL,
                cultural_significance TEXT NOT NULL,
                seasonality_data TEXT,
                location_data TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        
        # Junction table for contextual vocabulary terms
        conn.execute("""
            CREATE TABLE IF NOT EXISTS contextual_vocabulary_terms (
                contextual_vocab_id TEXT NOT NULL,
                vocabulary_entry_id TEXT NOT NULL,
                PRIMARY KEY (contextual_vocab_id, vocabulary_entry_id),
                FOREIGN KEY (contextual_vocab_id) REFERENCES contextual_vocabulary(id),
                FOREIGN KEY (vocabulary_entry_id) REFERENCES vocabulary_entries(id)
            )
        """)
        
        conn.commit()
    
    async def _create_indexes(self) -> None:
        """Create database indexes for efficient searching."""
        conn = await self._get_connection()
        
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_brij_term ON vocabulary_entries(brij_term)",
            "CREATE INDEX IF NOT EXISTS idx_category ON vocabulary_entries(category)",
            "CREATE INDEX IF NOT EXISTS idx_subcategory ON vocabulary_entries(subcategory)",
            "CREATE INDEX IF NOT EXISTS idx_verified ON vocabulary_entries(verified)",
            "CREATE INDEX IF NOT EXISTS idx_confidence ON vocabulary_entries(confidence)",
            "CREATE INDEX IF NOT EXISTS idx_needs_review ON vocabulary_entries(needs_review)",
            "CREATE INDEX IF NOT EXISTS idx_unknown_term ON unknown_terms(term)",
            "CREATE INDEX IF NOT EXISTS idx_context_type ON contextual_vocabulary(context_type)",
        ]
        
        for index_sql in indexes:
            conn.execute(index_sql)
        
        conn.commit()
    
    async def search_terms(
        self, 
        query: str, 
        filters: SearchFilters
    ) -> List[VocabularyEntry]:
        """Search for vocabulary terms with filters."""
        conn = await self._get_connection()
        
        # Build the SQL query dynamically based on filters
        base_query = """
            SELECT * FROM vocabulary_entries 
            WHERE (brij_term LIKE ? OR hindi_translation LIKE ? OR english_translation LIKE ?)
        """
        params = [f"%{query}%", f"%{query}%", f"%{query}%"]
        
        # Add category filters
        if filters.categories:
            category_placeholders = ",".join("?" * len(filters.categories))
            base_query += f" AND category IN ({category_placeholders})"
            params.extend([cat.value for cat in filters.categories])
        
        # Add subcategory filters
        if filters.subcategories:
            subcategory_placeholders = ",".join("?" * len(filters.subcategories))
            base_query += f" AND subcategory IN ({subcategory_placeholders})"
            params.extend(filters.subcategories)
        
        # Add verification filter
        if filters.verified_only:
            base_query += " AND verified = TRUE"
        
        # Add confidence filter
        if filters.min_confidence > 0:
            base_query += " AND confidence >= ?"
            params.append(filters.min_confidence)
        
        # Add tag filtering (requires JSON search)
        if filters.tags:
            for tag in filters.tags:
                base_query += " AND tags_data LIKE ?"
                params.append(f'%"{tag}"%')
        
        base_query += " ORDER BY confidence DESC, verified DESC LIMIT 100"
        
        cursor = conn.execute(base_query, params)
        rows = cursor.fetchall()
        
        return [self._row_to_vocabulary_entry(row) for row in rows]
    
    async def get_terms_by_category(
        self, 
        category: VocabularyCategory
    ) -> List[VocabularyEntry]:
        """Get all terms in a specific category."""
        conn = await self._get_connection()
        
        cursor = conn.execute(
            "SELECT * FROM vocabulary_entries WHERE category = ? ORDER BY brij_term",
            (category.value,)
        )
        rows = cursor.fetchall()
        
        return [self._row_to_vocabulary_entry(row) for row in rows]
    
    async def add_term(self, entry: VocabularyEntry) -> None:
        """Add a new vocabulary term."""
        conn = await self._get_connection()
        
        # Serialize complex fields to JSON
        pronunciation_data = json.dumps(entry.pronunciation.model_dump()) if entry.pronunciation else None
        cultural_context_data = json.dumps(entry.cultural_context.model_dump()) if entry.cultural_context else None
        examples_data = json.dumps([ex.model_dump() for ex in entry.examples])
        tags_data = json.dumps(entry.tags)
        
        # Handle category - could be enum or string
        category_value = entry.category.value if hasattr(entry.category, 'value') else entry.category
        
        conn.execute("""
            INSERT INTO vocabulary_entries (
                id, brij_term, hindi_translation, english_translation,
                category, subcategory, pronunciation_data, cultural_context_data,
                examples_data, tags_data, contributor, verified, source_file,
                confidence, needs_review, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            entry.id, entry.brij_term, entry.hindi_translation, entry.english_translation,
            category_value, entry.subcategory, pronunciation_data, cultural_context_data,
            examples_data, tags_data, entry.contributor, entry.verified, entry.source_file,
            entry.confidence, entry.needs_review, entry.created_at.isoformat(), entry.updated_at.isoformat()
        ))
        
        conn.commit()
    
    async def update_term(self, term_id: str, updates: Dict[str, Any]) -> None:
        """Update an existing vocabulary term."""
        conn = await self._get_connection()
        
        # Build dynamic update query
        set_clauses = []
        params = []
        
        for field, value in updates.items():
            if field in ['pronunciation', 'cultural_context', 'examples', 'tags']:
                # Handle complex fields that need JSON serialization
                if field == 'pronunciation' and value:
                    set_clauses.append("pronunciation_data = ?")
                    params.append(json.dumps(value.model_dump()))
                elif field == 'cultural_context' and value:
                    set_clauses.append("cultural_context_data = ?")
                    params.append(json.dumps(value.model_dump()))
                elif field == 'examples':
                    set_clauses.append("examples_data = ?")
                    params.append(json.dumps([ex.model_dump() for ex in value]))
                elif field == 'tags':
                    set_clauses.append("tags_data = ?")
                    params.append(json.dumps(value))
            else:
                # Handle simple fields
                set_clauses.append(f"{field} = ?")
                if hasattr(value, 'value'):  # Enum
                    params.append(value.value)
                else:
                    params.append(value)
        
        if set_clauses:
            set_clauses.append("updated_at = ?")
            params.append(asyncio.get_event_loop().time())
            params.append(term_id)
            
            query = f"UPDATE vocabulary_entries SET {', '.join(set_clauses)} WHERE id = ?"
            conn.execute(query, params)
            conn.commit()
    
    async def get_related_terms(self, term_id: str) -> List[VocabularyEntry]:
        """Get terms related to a given term based on tags and category."""
        conn = await self._get_connection()
        
        # First get the original term to find related terms
        cursor = conn.execute("SELECT * FROM vocabulary_entries WHERE id = ?", (term_id,))
        original_row = cursor.fetchone()
        
        if not original_row:
            return []
        
        original_entry = self._row_to_vocabulary_entry(original_row)
        
        # Find related terms by category and tags
        related_query = """
            SELECT * FROM vocabulary_entries 
            WHERE id != ? AND (
                category = ? OR 
                subcategory = ?
            )
            ORDER BY confidence DESC
            LIMIT 20
        """
        
        cursor = conn.execute(related_query, (
            term_id, 
            original_entry.category.value,
            original_entry.subcategory
        ))
        rows = cursor.fetchall()
        
        related_terms = [self._row_to_vocabulary_entry(row) for row in rows]
        
        # Filter by common tags if available
        if original_entry.tags:
            tag_filtered = []
            for term in related_terms:
                if any(tag in term.tags for tag in original_entry.tags):
                    tag_filtered.append(term)
            if tag_filtered:
                return tag_filtered[:10]
        
        return related_terms[:10]
    
    async def load_from_context_file(self, file_path: str) -> LoadResult:
        """Load vocabulary from a context file (product.md)."""
        # This is a placeholder implementation
        # In a real implementation, this would parse the product.md file
        # and extract Brij terms with their cultural context
        
        result = LoadResult(
            terms_loaded=0,
            terms_skipped=0,
            errors=[],
            unknown_cultural_references=[]
        )
        
        try:
            if not Path(file_path).exists():
                result.errors.append(f"Context file not found: {file_path}")
                return result
            
            # Placeholder: In real implementation, would parse product.md
            # and extract terms, translations, and cultural context
            result.errors.append("Context file parsing not yet implemented - requires product.md structure analysis")
            
        except Exception as e:
            result.errors.append(f"Error loading context file: {str(e)}")
        
        return result
    
    async def flag_unknown_term(self, term: str, context: str) -> None:
        """Flag an unknown term for review and potential context file addition."""
        conn = await self._get_connection()
        
        # Check if term is already flagged
        cursor = conn.execute("SELECT * FROM unknown_terms WHERE term = ?", (term,))
        existing = cursor.fetchone()
        
        if existing:
            # Increment frequency
            conn.execute(
                "UPDATE unknown_terms SET frequency = frequency + 1, updated_at = ? WHERE term = ?",
                (asyncio.get_event_loop().time(), term)
            )
        else:
            # Create new flag entry
            from uuid import uuid4
            from datetime import datetime
            
            flag_entry = UnknownTermFlag(
                id=str(uuid4()),
                term=term,
                context=context,
                user_query=context,
                frequency=1,
                priority="medium",
                suggested_for_context_file=True
            )
            
            conn.execute("""
                INSERT INTO unknown_terms (
                    id, term, context, user_query, frequency, priority,
                    suggested_for_context_file, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                flag_entry.id, flag_entry.term, flag_entry.context,
                flag_entry.user_query, flag_entry.frequency, flag_entry.priority,
                flag_entry.suggested_for_context_file,
                flag_entry.created_at.isoformat(), flag_entry.updated_at.isoformat()
            ))
        
        conn.commit()
    
    def _row_to_vocabulary_entry(self, row: sqlite3.Row) -> VocabularyEntry:
        """Convert database row to VocabularyEntry object."""
        from datetime import datetime
        from ..models.translation import PronunciationGuide, CulturalContext
        from ..models.vocabulary import UsageExample
        
        # Deserialize JSON fields
        pronunciation = None
        if row['pronunciation_data']:
            pronunciation_dict = json.loads(row['pronunciation_data'])
            pronunciation = PronunciationGuide(**pronunciation_dict)
        
        cultural_context = None
        if row['cultural_context_data']:
            context_dict = json.loads(row['cultural_context_data'])
            cultural_context = CulturalContext(**context_dict)
        
        examples = []
        if row['examples_data']:
            examples_list = json.loads(row['examples_data'])
            examples = [UsageExample(**ex) for ex in examples_list]
        
        tags = []
        if row['tags_data']:
            tags = json.loads(row['tags_data'])
        
        return VocabularyEntry(
            id=row['id'],
            brij_term=row['brij_term'],
            hindi_translation=row['hindi_translation'],
            english_translation=row['english_translation'],
            category=VocabularyCategory(row['category']),
            subcategory=row['subcategory'],
            pronunciation=pronunciation,
            cultural_context=cultural_context,
            examples=examples,
            tags=tags,
            contributor=row['contributor'],
            verified=bool(row['verified']),
            source_file=row['source_file'],
            confidence=row['confidence'],
            needs_review=bool(row['needs_review']),
            created_at=datetime.fromisoformat(row['created_at']),
            updated_at=datetime.fromisoformat(row['updated_at'])
        )
    
    async def close(self) -> None:
        """Close all database connections."""
        for conn in self._connection_pool.values():
            conn.close()
        self._connection_pool.clear()