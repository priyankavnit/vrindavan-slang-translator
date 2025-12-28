"""Tourism-specific translation and cultural guidance system."""

from typing import List, Optional, Dict, Any
from datetime import datetime

from ..core.interfaces import VocabularyDatabaseInterface
from ..models.vocabulary import VocabularyEntry, SearchFilters, LocationInfo
from ..models.translation import TranslationResult, CulturalContext, UsageContext
from ..models.base import VocabularyCategory, ContextType


class TourismTranslationSystem:
    """Tourism-focused translation system with location-specific features."""
    
    def __init__(self, vocabulary_db: VocabularyDatabaseInterface):
        """Initialize the tourism translation system.
        
        Args:
            vocabulary_db: Vocabulary database interface
        """
        self.vocabulary_db = vocabulary_db
        
        # Location-specific vocabulary mappings
        self._location_vocabulary = {
            'vrindavan': {
                'temples': ['banke_bihari', 'radha_raman', 'rangji', 'govind_dev'],
                'ghats': ['kesi_ghat', 'chir_ghat', 'kaliya_ghat'],
                'areas': ['loi_bazaar', 'chatikara_road', 'raman_reti']
            },
            'mathura': {
                'temples': ['krishna_janmabhoomi', 'dwarkadhish', 'vishram_ghat'],
                'areas': ['holi_gate', 'dampier_nagar', 'new_bus_stand']
            },
            'govardhan': {
                'sites': ['govardhan_hill', 'manasi_ganga', 'radha_kund', 'shyama_kund'],
                'temples': ['harideva', 'mukharvind']
            },
            'barsana': {
                'sites': ['radha_rani_temple', 'prem_sarovar', 'sankari_khor'],
                'festivals': ['lathmar_holi']
            }
        }
        
        # Travel phrase categories
        self._travel_phrases = {
            'greetings': ['namaste', 'radhe_radhe', 'jai_shri_krishna'],
            'directions': ['kahan_hai', 'kaise_jaun', 'kitni_door'],
            'temple_etiquette': ['darshan', 'aarti', 'prasad', 'parikrama'],
            'shopping': ['kitne_paise', 'kam_karo', 'accha_hai'],
            'accommodation': ['kamra', 'dharamshala', 'guest_house'],
            'food': ['khana', 'prasad', 'thali', 'lassi']
        }
        
        # Cultural etiquette guidelines
        self._etiquette_guidelines = {
            'temple_visit': [
                "Remove shoes before entering temples",
                "Dress modestly - cover shoulders and legs",
                "Use 'Radhe Radhe' as a respectful greeting",
                "Don't point feet towards deities",
                "Photography may be restricted in some areas"
            ],
            'local_interaction': [
                "Use respectful language and tone",
                "Learn basic Brij greetings like 'Radhe Radhe'",
                "Show respect for local customs and traditions",
                "Be patient with language barriers"
            ],
            'festival_participation': [
                "Ask permission before participating in rituals",
                "Follow local guidance for festival activities",
                "Respect sacred spaces and ceremonies",
                "Wear appropriate colors for specific festivals"
            ]
        }
    
    async def get_location_specific_vocabulary(
        self, 
        location: str, 
        category: Optional[str] = None
    ) -> List[VocabularyEntry]:
        """Get vocabulary specific to a location in Vrindavan area.
        
        Args:
            location: Location name (vrindavan, mathura, govardhan, barsana)
            category: Optional category filter (temples, ghats, areas, etc.)
            
        Returns:
            List of location-specific vocabulary entries
        """
        location_lower = location.lower()
        
        # Create search filters for tourism category
        search_filters = SearchFilters(
            categories=[VocabularyCategory.TOURISM],
            subcategories=['local_sites', 'temple_terms', 'directions'],
            verified_only=False,
            min_confidence=0.3,
            tags=[location_lower] if location_lower in self._location_vocabulary else []
        )
        
        # Search for location-tagged terms
        location_terms = await self.vocabulary_db.search_terms(
            location_lower, search_filters
        )
        
        # If no specific terms found, get general tourism vocabulary
        if not location_terms:
            general_filters = SearchFilters(
                categories=[VocabularyCategory.TOURISM],
                subcategories=['temple_terms', 'local_sites', 'etiquette'],
                verified_only=False,
                min_confidence=0.2
            )
            location_terms = await self.vocabulary_db.search_terms("", general_filters)
        
        # Filter by specific category if provided
        if category and location_lower in self._location_vocabulary:
            location_data = self._location_vocabulary[location_lower]
            if category in location_data:
                category_terms = []
                for term in location_terms:
                    if any(site in term.brij_term.lower() or site in term.tags 
                          for site in location_data[category]):
                        category_terms.append(term)
                return category_terms
        
        return location_terms
    
    async def get_travel_phrases(
        self, 
        phrase_category: str,
        context: Optional[str] = None
    ) -> List[VocabularyEntry]:
        """Get travel-related phrases for specific situations.
        
        Args:
            phrase_category: Category of phrases (greetings, directions, etc.)
            context: Optional context for more specific phrases
            
        Returns:
            List of relevant travel phrases
        """
        # Create search filters for tourism phrases
        search_filters = SearchFilters(
            categories=[VocabularyCategory.TOURISM],
            subcategories=['travel_phrases', 'etiquette'],
            tags=[phrase_category],
            verified_only=False,
            min_confidence=0.2
        )
        
        # Search for phrases in the specified category
        if phrase_category in self._travel_phrases:
            phrase_terms = []
            for phrase_key in self._travel_phrases[phrase_category]:
                terms = await self.vocabulary_db.search_terms(phrase_key, search_filters)
                phrase_terms.extend(terms)
            
            # Remove duplicates
            unique_terms = []
            seen_ids = set()
            for term in phrase_terms:
                if term.id not in seen_ids:
                    unique_terms.append(term)
                    seen_ids.add(term.id)
            
            return unique_terms
        
        # Fallback to general search
        return await self.vocabulary_db.search_terms(phrase_category, search_filters)
    
    async def get_cultural_etiquette_guidance(
        self, 
        situation: str,
        location: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get cultural etiquette guidance for specific situations.
        
        Args:
            situation: Type of situation (temple_visit, local_interaction, etc.)
            location: Optional specific location for targeted guidance
            
        Returns:
            Dictionary containing etiquette guidance and related phrases
        """
        guidance = {
            'situation': situation,
            'location': location,
            'guidelines': [],
            'key_phrases': [],
            'cultural_context': None
        }
        
        # Get general etiquette guidelines
        if situation in self._etiquette_guidelines:
            guidance['guidelines'] = self._etiquette_guidelines[situation].copy()
        
        # Get situation-specific phrases
        if situation == 'temple_visit':
            key_phrases = await self.get_travel_phrases('temple_etiquette')
            guidance['key_phrases'] = key_phrases
        elif situation == 'local_interaction':
            key_phrases = await self.get_travel_phrases('greetings')
            guidance['key_phrases'] = key_phrases
        elif situation == 'shopping':
            key_phrases = await self.get_travel_phrases('shopping')
            guidance['key_phrases'] = key_phrases
        
        # Add location-specific guidance
        if location:
            location_lower = location.lower()
            if location_lower in self._location_vocabulary:
                location_data = self._location_vocabulary[location_lower]
                
                # Add location-specific guidelines
                if location_lower == 'vrindavan':
                    guidance['guidelines'].extend([
                        "Vrindavan is considered sacred - maintain respectful behavior",
                        "Many temples have specific darshan timings",
                        "Parikrama (circumambulation) is common - follow the flow"
                    ])
                elif location_lower == 'mathura':
                    guidance['guidelines'].extend([
                        "Mathura is Krishna's birthplace - show special reverence",
                        "Krishna Janmabhoomi temple has security checks",
                        "Holi celebrations are particularly vibrant here"
                    ])
                
                # Get location-specific vocabulary
                location_vocab = await self.get_location_specific_vocabulary(location)
                guidance['location_vocabulary'] = location_vocab[:10]  # Limit results
        
        # Create cultural context
        guidance['cultural_context'] = CulturalContext(
            spiritual_significance=f"Guidance for respectful {situation} in sacred Brij region",
            historical_background="Brij region customs developed over centuries of devotional practice",
            cultural_references=[],
            appropriate_usage=[
                UsageContext(
                    situation=situation,
                    formality_level="respectful",
                    cultural_notes=f"Follow local customs for {situation}",
                    examples=guidance['guidelines'][:3]  # First 3 guidelines as examples
                )
            ],
            related_concepts=['respect', 'devotion', 'cultural_sensitivity'],
            source_file="tourism_system",
            confidence=0.8
        )
        
        return guidance
    
    async def search_with_tourism_context(
        self, 
        query: str,
        location: Optional[str] = None,
        travel_context: Optional[str] = None
    ) -> List[VocabularyEntry]:
        """Search vocabulary with tourism-specific context filtering.
        
        Args:
            query: Search query
            location: Optional location filter
            travel_context: Optional travel context (temple, shopping, etc.)
            
        Returns:
            Context-filtered search results
        """
        # Build search filters based on tourism context
        search_filters = SearchFilters(
            categories=[VocabularyCategory.TOURISM, VocabularyCategory.CULTURAL],
            subcategories=[],
            tags=[],
            verified_only=False,
            min_confidence=0.2
        )
        
        # Add location-specific tags
        if location:
            search_filters.tags.append(location.lower())
        
        # Add travel context tags
        if travel_context:
            search_filters.tags.append(travel_context.lower())
            
            # Map travel context to subcategories
            context_subcategory_map = {
                'temple': ['temple_terms', 'etiquette'],
                'shopping': ['local_sites', 'travel_phrases'],
                'directions': ['directions', 'transportation'],
                'accommodation': ['accommodation', 'travel_phrases'],
                'food': ['travel_phrases', 'local_customs']
            }
            
            if travel_context.lower() in context_subcategory_map:
                search_filters.subcategories.extend(
                    context_subcategory_map[travel_context.lower()]
                )
        
        # Perform the search
        results = await self.vocabulary_db.search_terms(query, search_filters)
        
        # If no tourism-specific results, expand search to include everyday terms
        if not results:
            expanded_filters = SearchFilters(
                categories=[
                    VocabularyCategory.TOURISM, 
                    VocabularyCategory.EVERYDAY,
                    VocabularyCategory.CULTURAL
                ],
                subcategories=[],
                tags=search_filters.tags,
                verified_only=False,
                min_confidence=0.1
            )
            results = await self.vocabulary_db.search_terms(query, expanded_filters)
        
        return results
    
    async def get_location_insights(self, location: str) -> Dict[str, Any]:
        """Get comprehensive cultural insights for a specific location.
        
        Args:
            location: Location name
            
        Returns:
            Dictionary with location insights, vocabulary, and cultural information
        """
        location_lower = location.lower()
        
        insights = {
            'location': location,
            'cultural_significance': '',
            'key_sites': [],
            'local_vocabulary': [],
            'etiquette_tips': [],
            'best_practices': []
        }
        
        # Get location-specific vocabulary
        location_vocab = await self.get_location_specific_vocabulary(location)
        insights['local_vocabulary'] = location_vocab
        
        # Add location-specific cultural information
        if location_lower == 'vrindavan':
            insights.update({
                'cultural_significance': 'Sacred town where Lord Krishna spent his childhood, center of Radha-Krishna devotion',
                'key_sites': ['Banke Bihari Temple', 'ISKCON Temple', 'Prem Mandir', 'Radha Raman Temple'],
                'etiquette_tips': [
                    'Use "Radhe Radhe" as greeting',
                    'Dress modestly in temples',
                    'Participate respectfully in aarti',
                    'Follow parikrama path clockwise'
                ],
                'best_practices': [
                    'Visit temples during aarti times for best experience',
                    'Try local prasad and traditional sweets',
                    'Learn basic Brij phrases for better interaction',
                    'Respect photography restrictions'
                ]
            })
        elif location_lower == 'mathura':
            insights.update({
                'cultural_significance': 'Birthplace of Lord Krishna, ancient city with rich spiritual heritage',
                'key_sites': ['Krishna Janmabhoomi', 'Dwarkadhish Temple', 'Vishram Ghat', 'Kans Qila'],
                'etiquette_tips': [
                    'Show special reverence at birthplace',
                    'Follow security procedures at main temple',
                    'Respect local Holi traditions',
                    'Use respectful language'
                ],
                'best_practices': [
                    'Visit early morning for peaceful darshan',
                    'Experience Yamuna aarti at Vishram Ghat',
                    'Learn about Krishna leelas',
                    'Participate in local festivals respectfully'
                ]
            })
        elif location_lower == 'govardhan':
            insights.update({
                'cultural_significance': 'Sacred hill lifted by Krishna, important pilgrimage site',
                'key_sites': ['Govardhan Hill', 'Radha Kund', 'Shyama Kund', 'Manasi Ganga'],
                'etiquette_tips': [
                    'Perform parikrama with devotion',
                    'Respect the sacred stones',
                    'Follow traditional pilgrimage customs',
                    'Maintain cleanliness around kunds'
                ],
                'best_practices': [
                    'Start parikrama early morning',
                    'Carry water and wear comfortable shoes',
                    'Visit during cooler months',
                    'Learn significance of each site'
                ]
            })
        elif location_lower == 'barsana':
            insights.update({
                'cultural_significance': 'Birthplace of Radha Rani, famous for Lathmar Holi',
                'key_sites': ['Radha Rani Temple', 'Prem Sarovar', 'Sankari Khor', 'Kirti Temple'],
                'etiquette_tips': [
                    'Show special devotion to Radha Rani',
                    'Respect Lathmar Holi traditions',
                    'Follow temple dress codes',
                    'Participate respectfully in celebrations'
                ],
                'best_practices': [
                    'Visit during Holi for unique experience',
                    'Climb to hilltop temple for darshan',
                    'Learn about Radha-Krishna leelas',
                    'Respect local women during Lathmar Holi'
                ]
            })
        
        return insights