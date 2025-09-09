import json
import requests
import os
import time
import re
from typing import List, Dict
from config import NGROK_URL

class GraniteAnalyzer:
    """Handles communication with IBM Granite services using hosted Collab via ngrok"""
    
    def __init__(self, api_key: str = None, model: str = None):
        """
        Initialize IBM Granite analyzer with API access
        
        Args:
            api_key (str): API key (not used for hosted IBM Granite)
            model (str): Model to use (not used for hosted IBM Granite)
        """
        self.ngrok_url = NGROK_URL
        self.api_available = True  # Hosted model is always available
        
        print("Successfully configured IBM Granite model with hosted Collab via ngrok")
    
    def _get_api_key(self):
        """Get API key from environment variables (not used for hosted IBM Granite)"""
        return None
    
    def analyze_entities(self, text: str) -> List[Dict]:
        """
        Extract entities from text using hosted IBM Granite via ngrok
        
        Args:
            text (str): Text to analyze
            
        Returns:
            List[Dict]: Entities extracted from the text
        """
        try:
            # Use hosted IBM Granite model via ngrok
            payload = {"prompt": f"Extract named entities from this legal text: {text[:500]}"}
            
            response = requests.post(
                f"{self.ngrok_url}/generate",
                json=payload,
                stream=True,
                timeout=30
            )
            
            if response.status_code == 200:
                result_text = ""
                for line in response.iter_lines():
                    if line:
                        result_text += line.decode("utf-8").replace("data: ", "")
                
                # Parse the result to extract entities
                entities = self._parse_entities_from_response(result_text)
                print(f"Successfully extracted {len(entities)} entities using hosted IBM Granite")
                return entities
            else:
                print(f"Error analyzing entities with hosted IBM Granite: {response.status_code} - {response.text}")
                print("Using fallback method for entity extraction")
                return self._simple_ner_extraction(text)
        except Exception as e:
            print(f"Error analyzing entities with hosted IBM Granite: {str(e)}")
            print("Using fallback method for entity extraction")
            return self._simple_ner_extraction(text)
    
    def _parse_entities_from_response(self, response_text: str) -> List[Dict]:
        """
        Parse entities from the model response
        
        Args:
            response_text (str): Raw response text from the model
            
        Returns:
            List[Dict]: Parsed entities
        """
        # This is a simple parser - in practice, you might want to use a more robust JSON parser
        entities = []
        try:
            # Try to find JSON in the response
            start = response_text.find('[')
            end = response_text.rfind(']') + 1
            if start != -1 and end != -1:
                json_str = response_text[start:end]
                entities = json.loads(json_str)
            else:
                # If no JSON found, create a simple entity from the response
                entities = [{"text": response_text[:100], "type": "ENTITY", "relevance": 0.8}]
        except:
            # If parsing fails, create a simple entity from the response
            entities = [{"text": response_text[:100], "type": "ENTITY", "relevance": 0.8}]
        return entities
    
    def simplify_text(self, text: str) -> str:
        """
        Simplify text using hosted IBM Granite model via ngrok
        
        Args:
            text (str): Text to simplify
            
        Returns:
            str: Simplified text
        """
        try:
            # Use hosted IBM Granite model via ngrok
            payload = {"prompt": f"Simplify this legal text for a layperson: {text}"}
            
            response = requests.post(
                f"{self.ngrok_url}/generate",
                json=payload,
                stream=True,
                timeout=30
            )
            
            if response.status_code == 200:
                simplified_text = ""
                for line in response.iter_lines():
                    if line:
                        simplified_text += line.decode("utf-8").replace("data: ", "")
                print("Successfully simplified text using hosted IBM Granite")
                return simplified_text
            else:
                print(f"Error simplifying text with hosted IBM Granite: {response.status_code} - {response.text}")
                print("Using fallback method for text simplification")
                return self._basic_simplification(text)
        except Exception as e:
            print(f"Error simplifying text with hosted IBM Granite: {str(e)}")
            print("Using fallback method for text simplification")
            return self._basic_simplification(text)
    
    def classify_document(self, text: str) -> dict:
        """
        Classify document type using hosted IBM Granite model via ngrok
        
        Args:
            text (str): Document text to classify
            
        Returns:
            dict: Document classification with type, description, and confidence
        """
        try:
            # Use hosted IBM Granite model via ngrok
            payload = {
                "prompt": f"""Classify this legal document. Respond with ONLY a JSON object in this exact format:
{{"type": "Document Type", "description": "Brief description of this document type", "confidence": 0.95}}

Choose from these categories ONLY:
- Non-Disclosure Agreement (NDA)
- Employment Contract
- Lease Agreement
- Service Agreement
- Purchase Agreement
- General Legal Document

Document text: {text[:1500]}"""
            }
            
            response = requests.post(
                f"{self.ngrok_url}/generate",
                json=payload,
                stream=True,
                timeout=30
            )
            
            if response.status_code == 200:
                response_text = ""
                for line in response.iter_lines():
                    if line:
                        response_text += line.decode("utf-8").replace("data: ", "")
                
                # Try to parse the JSON response
                try:
                    classification = json.loads(response_text.strip())
                except:
                    # If JSON parsing fails, use keyword-based classification
                    classification = self._keyword_based_classification(text)
                
                print(f"Successfully classified document as: {classification.get('type', 'Unknown')}")
                return classification
            else:
                print(f"Error classifying document with hosted IBM Granite: {response.status_code} - {response.text}")
                print("Using fallback method for document classification")
                return self._keyword_based_classification(text)
        except Exception as e:
            print(f"Error classifying document with hosted IBM Granite: {str(e)}")
            print("Using fallback method for document classification")
            return self._keyword_based_classification(text)
    
    def _simple_ner_extraction(self, text: str) -> List[Dict]:
        """
        Simple NER extraction as fallback (basic implementation)
        
        Args:
            text (str): Text to analyze
            
        Returns:
            List[Dict]: Simple entity extraction
        """
        # This is a very basic implementation - in a real scenario, you might want to
        # use a dedicated NER model or library
        entities = []
        
        # Simple pattern matching for common legal entities
        import re
        
        # Find potential company names (all caps phrases)
        companies = re.findall(r'\b[A-Z][A-Z\s&]{2,}[A-Z]\b', text)
        for company in companies[:5]:  # Limit to first 5
            entities.append({
                'text': company.strip(),
                'type': 'ORGANIZATION',
                'relevance': 0.8
            })
        
        # Find potential dates
        dates = re.findall(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b', text)
        for date in dates[:3]:  # Limit to first 3
            entities.append({
                'text': date,
                'type': 'DATE',
                'relevance': 0.9
            })
        
        # Find potential monetary amounts
        amounts = re.findall(r'\$\d+(?:,\d{3})*(?:\.\d{2})?', text)
        for amount in amounts[:3]:  # Limit to first 3
            entities.append({
                'text': amount,
                'type': 'MONEY',
                'relevance': 0.9
            })
        
        return entities
    
    def _basic_simplification(self, text: str) -> str:
        """
        Basic text simplification (fallback method)
        
        Args:
            text (str): Text to simplify
            
        Returns:
            str: Simplified text
        """
        # Simple replacements for legal terms
        replacements = {
            "hereinafter": "from now on",
            "hereby": "by this",
            "hereunder": "under this",
            "notwithstanding": "despite",
            "whereas": "because",
            "shall": "must",
            "may": "can",
            "prior to": "before",
            "subsequent to": "after",
            "in the event that": "if",
            "in accordance with": "following",
            "pursuant to": "according to",
        }
        
        simplified = text
        for complex_term, simple_term in replacements.items():
            simplified = simplified.replace(complex_term, simple_term)
            simplified = simplified.replace(complex_term.capitalize(), simple_term)
        
        return simplified
    
    def _keyword_based_classification(self, text: str) -> dict:
        """
        Classify document based on keyword matching (fallback method)
        
        Args:
            text (str): Document text to classify
            
        Returns:
            dict: Document classification with type, description, and confidence
        """
        text_lower = text.lower()
        
        # Document type keywords with descriptions
        document_keywords = {
            "Non-Disclosure Agreement (NDA)": {
                "keywords": [
                    "confidential", "disclosure", "secrecy", "non-disclosure", 
                    "confidentiality agreement", "nda", "proprietary information",
                    "trade secrets", "mutual confidentiality"
                ],
                "description": "An agreement that protects confidential information shared between parties."
            },
            "Employment Contract": {
                "keywords": [
                    "employment", "employee", "employer", "salary", "wages", 
                    "benefits", "termination", "job duties", "position", "compensation",
                    "vacation", "sick leave", "non-compete", "work hours"
                ],
                "description": "A contract between an employer and employee outlining terms of employment."
            },
            "Lease Agreement": {
                "keywords": [
                    "lease", "rent", "tenant", "landlord", "property", 
                    "premises", "monthly rent", "security deposit", "landlord",
                    "tenant", "dwelling", "lease term", "rental agreement"
                ],
                "description": "A contract between a landlord and tenant for the use of property."
            },
            "Service Agreement": {
                "keywords": [
                    "services", "service provider", "client", "deliverables", 
                    "payment terms", "scope of work", "service level", "contractor",
                    "independent contractor", "consulting", "professional services"
                ],
                "description": "A contract that outlines services to be provided and payment terms."
            },
            "Purchase Agreement": {
                "keywords": [
                    "purchase", "sale", "buyer", "seller", "consideration", 
                    "purchase price", "goods", "seller", "buyer", "asset purchase",
                    "sales agreement", "acquisition"
                ],
                "description": "A contract between a buyer and seller for the purchase of goods or assets."
            }
        }
        
        scores = {}
        
        # Calculate keyword match scores for each document type
        for doc_type, data in document_keywords.items():
            keywords = data["keywords"]
            score = 0
            for keyword in keywords:
                score += text_lower.count(keyword.lower())
            scores[doc_type] = {
                "score": score,
                "description": data["description"]
            }
        
        # Find document type with highest score
        if any(data["score"] > 0 for data in scores.values()):
            best_match = max(scores, key=lambda x: scores[x]["score"])
            return {
                "type": best_match,
                "description": scores[best_match]["description"],
                "confidence": min(scores[best_match]["score"] / 10, 1.0)  # Normalize confidence
            }
        else:
            return {
                "type": "General Legal Document",
                "description": "A general legal document that doesn't fit into specific categories.",
                "confidence": 0.1
            }


class HFAnalyzer:
    """Handles communication with Hugging Face services"""
    
    def __init__(self, api_key: str, model: str = "facebook/bart-large-cnn"):
        """
        Initialize Hugging Face analyzer
        
        Args:
            api_key (str): Hugging Face API key
            model (str): Model to use for text processing
        """
        self.api_key = api_key
        self.model = model
        self.hf_available = bool(api_key and api_key != 'your_huggingface_api_key_here')
    
    def analyze_entities(self, text: str) -> List[Dict]:
        """
        Extract entities from text using Hugging Face NER pipeline
        
        Args:
            text (str): Text to analyze
            
        Returns:
            List[Dict]: Entities extracted from the text
        """
        if not self.hf_available:
            return []
            
        try:
            # Use Hugging Face NER pipeline
            API_URL = f"https://api-inference.huggingface.co/models/dbmdz/bert-large-cased-finetuned-conll03-english"
            headers = {"Authorization": f"Bearer {self.api_key}"}
            
            payload = {
                "inputs": text,
                "parameters": {
                    "aggregation_strategy": "simple"
                }
            }
            
            response = requests.post(API_URL, headers=headers, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                # Format entities
                formatted_entities = []
                for entity in result:
                    formatted_entities.append({
                        'text': entity.get('word', ''),
                        'type': entity.get('entity_group', ''),
                        'relevance': entity.get('score', 0)
                    })
                return formatted_entities
            else:
                print(f"Error analyzing entities with Hugging Face: {response.status_code} - {response.text}")
                return []
        except Exception as e:
            print(f"Error analyzing entities with Hugging Face: {str(e)}")
            return []
    
    def simplify_text(self, text: str) -> str:
        """
        Simplify text using Hugging Face summarization model
        
        Args:
            text (str): Text to simplify
            
        Returns:
            str: Simplified text
        """
        if not self.hf_available:
            return self._basic_simplification(text)
            
        try:
            # Use Hugging Face summarization model
            API_URL = f"https://api-inference.huggingface.co/models/facebook/bart-large-cnn"
            headers = {"Authorization": f"Bearer {self.api_key}"}
            
            # For simplification, we'll use a prompt-based approach
            payload = {
                "inputs": f"Simplify this legal text for a layperson: {text}",
                "parameters": {
                    "max_length": min(100, len(text) // 2),
                    "min_length": 20,
                    "do_sample": False
                }
            }
            
            response = requests.post(API_URL, headers=headers, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get('generated_text', text)
                else:
                    return text
            else:
                print(f"Error simplifying text with Hugging Face: {response.status_code} - {response.text}")
                return self._basic_simplification(text)
        except Exception as e:
            print(f"Error simplifying text with Hugging Face: {str(e)}")
            return self._basic_simplification(text)
    
    def _basic_simplification(self, text: str) -> str:
        """
        Basic text simplification (fallback method)
        
        Args:
            text (str): Text to simplify
            
        Returns:
            str: Simplified text
        """
        # Simple replacements for legal terms
        replacements = {
            "hereinafter": "from now on",
            "hereby": "by this",
            "hereunder": "under this",
            "notwithstanding": "despite",
            "whereas": "because",
            "shall": "must",
            "may": "can",
            "prior to": "before",
            "subsequent to": "after",
            "in the event that": "if",
            "in accordance with": "following",
            "pursuant to": "according to",
        }
        
        simplified = text
        for complex_term, simple_term in replacements.items():
            simplified = simplified.replace(complex_term, simple_term)
            simplified = simplified.replace(complex_term.capitalize(), simple_term)
        
        return simplified


class EntityExtractor:
    """Extracts named entities from legal clauses using Granite NLU"""
    
    def __init__(self, granite_analyzer):
        """
        Initialize entity extractor
        
        Args:
            granite_analyzer: GraniteAnalyzer instance
        """
        self.granite_analyzer = granite_analyzer
    
    def extract_entities(self, clauses):
        """
        Extract entities from a list of clauses
        
        Args:
            clauses (list): List of clause strings
            
        Returns:
            list: List of entity lists (one for each clause)
        """
        entities_list = []
        
        # Limit to first 10 clauses to reduce processing time and API calls
        clauses_to_process = clauses[:10]
        
        for clause in clauses_to_process:
            try:
                # Get entities from Granite NLU
                entities = self.granite_analyzer.analyze_entities(clause)
                
                # Format entities for display
                formatted_entities = self._format_entities(entities)
                entities_list.append(formatted_entities)
            except Exception as e:
                # If Granite fails, return empty list for this clause
                print(f"Error extracting entities from clause: {str(e)}")
                entities_list.append([])
        
        # For remaining clauses, add empty entity lists
        for i in range(len(clauses_to_process), len(clauses)):
            entities_list.append([])
        
        return entities_list
    
    def _format_entities(self, entities):
        """
        Format entities for display, prioritizing specific types:
        Parties, Dates, Legal Keywords, Legal Context, Obligations
        
        Args:
            entities (list): Raw entities from Granite
            
        Returns:
            list: Formatted entity strings (limited to top 3 most relevant)
        """
        formatted = []
        
        # Handle different entity formats
        if isinstance(entities, list):
            for entity in entities:
                if isinstance(entity, dict):
                    entity_text = entity.get('text', '')
                    entity_type = entity.get('type', '')
                    relevance = entity.get('relevance', 0)
                    
                    # Only include entities with high relevance
                    if relevance > 0.5:
                        formatted.append(f"{entity_text} ({entity_type})")
                else:
                    # Handle string entities
                    formatted.append(str(entity))
        elif isinstance(entities, dict):
            # Handle single entity dict
            entity_text = entities.get('text', '')
            entity_type = entities.get('type', '')
            relevance = entities.get('relevance', 0)
            
            if relevance > 0.5:
                formatted.append(f"{entity_text} ({entity_type})")
        
        # Prioritize specific entity types
        priority_types = ['PARTY', 'PERSON', 'ORGANIZATION', 'DATE', 'LEGAL_TERM', 'OBLIGATION', 'MONETARY_VALUE']
        prioritized_entities = []
        
        # First, add entities of priority types
        for entity in formatted:
            for priority_type in priority_types:
                if priority_type in entity:
                    prioritized_entities.append(entity)
                    break
        
        # Then add remaining entities
        for entity in formatted:
            if entity not in prioritized_entities:
                prioritized_entities.append(entity)
        
        # Limit to top 3 most relevant entities
        return prioritized_entities[:3]


class DocumentClassifier:
    """Classifies legal documents into categories"""
    
    def __init__(self, granite_analyzer):
        """
        Initialize document classifier
        
        Args:
            granite_analyzer: GraniteAnalyzer instance
        """
        self.granite_analyzer = granite_analyzer
    
    def classify_document(self, text):
        """
        Classify a legal document based on its content
        
        Args:
            text (str): Document text to classify
            
        Returns:
            dict: Document classification with type, description, and confidence
        """
        try:
            # Use Granite analyzer for document classification
            result = self.granite_analyzer.classify_document(text)
            # Ensure we return a dict
            if isinstance(result, str):
                return {
                    "type": result,
                    "description": "Document classification result",
                    "confidence": 0.8
                }
            return result
        except Exception as e:
            # If Granite fails, use basic keyword-based classification
            print(f"Error classifying document with Granite: {str(e)}")
            return self._keyword_based_classification(text)
    
    def _keyword_based_classification(self, text):
        """
        Classify document based on keyword matching
        
        Args:
            text (str): Document text to classify
            
        Returns:
            dict: Document classification with type, description, and confidence
        """
        text_lower = text.lower()
        
        # Document type keywords with enhanced context including Indian document types
        document_keywords = {
            "Non-Disclosure Agreement (NDA)": {
                "keywords": [
                    "confidential", "disclosure", "secrecy", "non-disclosure", 
                    "confidentiality agreement", "nda", "proprietary information",
                    "trade secrets", "mutual confidentiality", "nondisclosure"
                ],
                "description": "An agreement that protects confidential information shared between parties."
            },
            "Employment Contract": {
                "keywords": [
                    "employment", "employee", "employer", "salary", "wages", 
                    "benefits", "termination", "job duties", "position", "compensation",
                    "vacation", "sick leave", "non-compete", "work hours", "hire"
                ],
                "description": "A contract between an employer and employee outlining terms of employment."
            },
            "Lease Agreement": {
                "keywords": [
                    "lease", "rent", "tenant", "landlord", "property", 
                    "premises", "monthly rent", "security deposit", "landlord",
                    "tenant", "dwelling", "lease term", "rental agreement", "rented"
                ],
                "description": "A contract between a landlord and tenant for the use of property."
            },
            "Service Agreement": {
                "keywords": [
                    "services", "service provider", "client", "deliverables", 
                    "payment terms", "scope of work", "service level", "contractor",
                    "independent contractor", "consulting", "professional services", "engagement"
                ],
                "description": "A contract that outlines services to be provided and payment terms."
            },
            "Purchase Agreement": {
                "keywords": [
                    "purchase", "sale", "buyer", "seller", "consideration", 
                    "purchase price", "goods", "seller", "buyer", "asset purchase",
                    "sales agreement", "acquisition", "sold"
                ],
                "description": "A contract between a buyer and seller for the purchase of goods or assets."
            },
            # Indian Document Types
            "Indian Sale Deed (Conveyance Deed)": {
                "keywords": [
                    "sale deed", "conveyance deed", "property transfer", "stamp duty",
                    "registration", "vendor", "purchaser", "consideration", "property description",
                    "schedule property", "executed by", "indian registration act"
                ],
                "description": "A legal document that transfers ownership of property from seller to buyer in India."
            },
            "Indian Gift Deed": {
                "keywords": [
                    "gift deed", "donor", "donee", "gift", "property", "love and affection",
                    "without consideration", "registered", "indian registration act"
                ],
                "description": "A legal document that transfers property from one person to another without consideration in India."
            },
            "Indian Will": {
                "keywords": [
                    "will", "testator", "executor", "beneficiary", "probate", "inheritance",
                    "legacy", "devise", "bequeath", "last will", "indian succession act"
                ],
                "description": "A legal document that specifies how a person's property should be distributed after death in India."
            },
            "Indian Power of Attorney": {
                "keywords": [
                    "power of attorney", "principal", "agent", "attorney", "authority",
                    "registration", "revocation", "general power", "special power", "indian registration act"
                ],
                "description": "A legal document that grants someone the authority to act on behalf of another person in India."
            },
            "Indian Partnership Deed": {
                "keywords": [
                    "partnership", "partners", "firm", "profit sharing", "capital contribution",
                    "business", "partnership act", "dissolution", "indian partnership act"
                ],
                "description": "A legal document that outlines the terms of a business partnership in India."
            },
            "Indian Rent Agreement": {
                "keywords": [
                    "rent agreement", "lease agreement", "landlord", "tenant", "monthly rent",
                    "security deposit", "tenancy", "premises", "rental", "indian rent control act"
                ],
                "description": "A legal document that establishes the terms of a rental agreement in India."
            }
        }
        
        scores = {}
        
        # Calculate keyword match scores for each document type
        for doc_type, data in document_keywords.items():
            keywords = data["keywords"]
            score = 0
            for keyword in keywords:
                score += text_lower.count(keyword.lower())
            scores[doc_type] = {
                "score": score,
                "description": data["description"]
            }
        
        # Find document type with highest score
        if any(data["score"] > 0 for data in scores.values()):
            best_match = max(scores, key=lambda x: scores[x]["score"])
            return {
                "type": best_match,
                "description": scores[best_match]["description"],
                "confidence": min(scores[best_match]["score"] / 5, 1.0)  # Normalize confidence
            }
        else:
            return {
                "type": "General Legal Document",
                "description": "A general legal document that doesn't fit into specific categories.",
                "confidence": 0.1
            }