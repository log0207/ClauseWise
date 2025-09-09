import json
import requests
import os
import time
from typing import List, Dict
from config import NGROK_URL

class MultiModelAnalyzer:
    """Handles communication with multiple AI models through free APIs"""
    
    def __init__(self, hf_api_key: str = None, anthropic_api_key: str = None, google_api_key: str = None):
        """
        Initialize multi-model analyzer with API keys
        
        Args:
            hf_api_key (str): Hugging Face API key
            anthropic_api_key (str): Anthropic API key for Claude (deprecated)
            google_api_key (str): Google API key for Gemini
        """
        self.hf_api_key = hf_api_key if hf_api_key else os.getenv('HF_API_KEY', '')
        self.anthropic_api_key = anthropic_api_key if anthropic_api_key else os.getenv('ANTHROPIC_API_KEY', '')
        self.google_api_key = google_api_key if google_api_key else os.getenv('GOOGLE_API_KEY', '')
        self.ngrok_url = NGROK_URL  # Ngrok URL for hosted IBM Granite
        self.models = {
            'mistral': 'mistralai/Mistral-7B-Instruct-v0.2',
            'zephyr': 'HuggingFaceH4/zephyr-7b-beta',
            'legal_bert': 'nlpaueb/legal-bert-base-uncased'
        }
    
    def analyze_entities_with_granite(self, text: str) -> List[Dict]:
        """
        Extract entities using hosted IBM Granite model via ngrok
        
        Args:
            text (str): Text to analyze
            
        Returns:
            List[Dict]: Entities extracted from the text
        """
        try:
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
                return []
        except Exception as e:
            print(f"Error analyzing entities with hosted IBM Granite: {str(e)}")
            return []
    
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
    
    def analyze_entities_with_mistral(self, text: str) -> List[Dict]:
        """
        Extract entities using Mistral model via Hugging Face API
        
        Args:
            text (str): Text to analyze
            
        Returns:
            List[Dict]: Entities extracted from the text
        """
        if not self.hf_api_key:
            return []
            
        try:
            API_URL = f"https://api-inference.huggingface.co/models/{self.models['mistral']}"
            headers = {"Authorization": f"Bearer {self.hf_api_key}"}
            
            prompt = f"""Extract named entities from this legal text. 
            Return ONLY a JSON array of objects with 'text', 'type', and 'relevance' fields.
            Example format: [{{"text": "John Doe", "type": "PERSON", "relevance": 0.95}}]
            
            Text: {text[:500]}"""
            
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 300,
                    "temperature": 0.1,
                    "do_sample": False
                }
            }
            
            response = requests.post(API_URL, headers=headers, json=payload)
            
            # Handle model loading
            if response.status_code == 503:
                # Model is loading, wait and retry
                retry_after = response.headers.get('Retry-After', 30)
                print(f"Mistral model is loading. Waiting for {retry_after} seconds...")
                time.sleep(int(retry_after))
                response = requests.post(API_URL, headers=headers, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    generated_text = result[0].get('generated_text', '')
                    # Find the JSON part in the response
                    start = generated_text.find('[')
                    end = generated_text.rfind(']') + 1
                    if start != -1 and end != -1:
                        json_str = generated_text[start:end]
                        try:
                            entities = json.loads(json_str)
                            print(f"Successfully extracted {len(entities)} entities using Mistral")
                            return entities
                        except json.JSONDecodeError:
                            print("JSON decode error with Mistral, returning empty list")
                            return []
                    else:
                        print("Could not find JSON in Mistral response")
                        return []
                else:
                    print("Empty response from Mistral API")
                    return []
            else:
                print(f"Error analyzing entities with Mistral: {response.status_code} - {response.text}")
                return []
        except Exception as e:
            print(f"Error analyzing entities with Mistral: {str(e)}")
            return []
    
    def simplify_text_with_zephyr(self, text: str) -> str:
        """
        Simplify text using Zephyr model via Hugging Face API
        
        Args:
            text (str): Text to simplify
            
        Returns:
            str: Simplified text
        """
        if not self.hf_api_key:
            return text
            
        try:
            API_URL = f"https://api-inference.huggingface.co/models/{self.models['zephyr']}"
            headers = {"Authorization": f"Bearer {self.hf_api_key}"}
            
            prompt = f"<|system|>You are a helpful legal assistant that simplifies complex legal language for laypersons. Use plain English and avoid legal jargon.<|end|>\n<|user|>Simplify this legal text for a layperson: {text}<|end|>\n<|assistant|>"
            
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": min(200, len(text) // 2),
                    "temperature": 0.7,
                    "do_sample": True
                }
            }
            
            response = requests.post(API_URL, headers=headers, json=payload)
            
            # Handle model loading
            if response.status_code == 503:
                # Model is loading, wait and retry
                retry_after = response.headers.get('Retry-After', 30)
                print(f"Zephyr model is loading. Waiting for {retry_after} seconds...")
                time.sleep(int(retry_after))
                response = requests.post(API_URL, headers=headers, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    response_text = result[0].get('generated_text', text)
                    # Extract only the assistant's response
                    if "<|assistant|>" in response_text:
                        simplified = response_text.split("<|assistant|>")[-1].strip()
                        print("Successfully simplified text using Zephyr")
                        return simplified
                    print("Successfully simplified text using Zephyr")
                    return response_text
                else:
                    print("Empty response from Zephyr API")
                    return text
            else:
                print(f"Error simplifying text with Zephyr: {response.status_code} - {response.text}")
                return text
        except Exception as e:
            print(f"Error simplifying text with Zephyr: {str(e)}")
            return text
    
    def classify_document_with_legal_bert(self, text: str) -> dict:
        """
        Classify document using Legal-BERT model via Hugging Face API
        
        Args:
            text (str): Document text to classify
            
        Returns:
            dict: Document classification with type, description, and confidence
        """
        if not self.hf_api_key:
            return {"type": "Unknown", "description": "No API key available", "confidence": 0.0}
            
        try:
            API_URL = f"https://api-inference.huggingface.co/models/{self.models['legal_bert']}"
            headers = {"Authorization": f"Bearer {self.hf_api_key}"}
            
            # For document classification with Legal-BERT, we'll use a zero-shot classification approach
            candidate_labels = [
                "Non-Disclosure Agreement", "Employment Contract", "Lease Agreement", 
                "Service Agreement", "Purchase Agreement", "General Legal Document"
            ]
            
            payload = {
                "inputs": text[:1000],
                "parameters": {
                    "candidate_labels": candidate_labels
                }
            }
            
            response = requests.post(API_URL, headers=headers, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, dict) and 'labels' in result and 'scores' in result:
                    # Get the highest scoring label
                    best_label = result['labels'][0]
                    best_score = result['scores'][0]
                    
                    # Map to descriptions
                    descriptions = {
                        "Non-Disclosure Agreement": "An agreement that protects confidential information shared between parties.",
                        "Employment Contract": "A contract between an employer and employee outlining terms of employment.",
                        "Lease Agreement": "A contract between a landlord and tenant for the use of property.",
                        "Service Agreement": "A contract that outlines services to be provided and payment terms.",
                        "Purchase Agreement": "A contract between a buyer and seller for the purchase of goods or assets.",
                        "General Legal Document": "A general legal document that doesn't fit into specific categories."
                    }
                    
                    return {
                        "type": best_label,
                        "description": descriptions.get(best_label, "A legal document of unspecified type."),
                        "confidence": best_score
                    }
                else:
                    print("Unexpected response format from Legal-BERT")
                    return {"type": "Unknown", "description": "Classification failed", "confidence": 0.0}
            else:
                print(f"Error classifying document with Legal-BERT: {response.status_code} - {response.text}")
                return {"type": "Unknown", "description": "Classification failed", "confidence": 0.0}
        except Exception as e:
            print(f"Error classifying document with Legal-BERT: {str(e)}")
            return {"type": "Unknown", "description": "Classification failed", "confidence": 0.0}
    
    def analyze_risks_with_claude(self, text: str) -> List[Dict]:
        """
        Analyze legal risks using Gemini via Google API (Claude deprecated)
        
        Args:
            text (str): Document text to analyze for risks
            
        Returns:
            List[Dict]: List of identified risks with severity and explanations
        """
        # Deprecated: Using Gemini instead of Claude
        return self.analyze_risks_with_gemini(text)
    
    def compare_documents_with_claude(self, doc1_text: str, doc2_text: str) -> Dict:
        """
        Compare two legal documents using Gemini via Google API (Claude deprecated)
        
        Args:
            doc1_text (str): First document text
            doc2_text (str): Second document text
            
        Returns:
            Dict: Comparison results including similarities and differences
        """
        # Deprecated: Using Gemini instead of Claude
        return self.compare_documents_with_gemini(doc1_text, doc2_text)
    
    def analyze_risks_with_gemini(self, text: str) -> List[Dict]:
        """
        Analyze legal risks using Gemini via Google API
        
        Args:
            text (str): Document text to analyze for risks
            
        Returns:
            List[Dict]: List of identified risks with severity and explanations (limited to top 5)
        """
        if not self.google_api_key:
            return []
            
        try:
            API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={self.google_api_key}"
            headers = {
                "Content-Type": "application/json"
            }
            
            prompt = f"""Analyze this legal document for potential risks. Return ONLY a JSON array with MAXIMUM 5 risk objects.
            Each risk object should have these fields:
            - "risk": Brief description of the risk (max 50 characters)
            - "severity": "high", "medium", or "low"
            - "explanation": Concise explanation of why this is a risk (max 100 characters)
            - "recommendation": How to mitigate this risk (max 100 characters)
            
            Document: {text[:800]}"""
            
            payload = {
                "contents": [{
                    "parts": [{
                        "text": prompt
                    }]
                }],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": 800  # Reduced token limit for concise responses
                }
            }
            
            response = requests.post(API_URL, headers=headers, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                if "candidates" in result and len(result["candidates"]) > 0:
                    response_text = result["candidates"][0]["content"]["parts"][0]["text"]
                    # Try to extract JSON from the response
                    start = response_text.find('[')
                    end = response_text.rfind(']') + 1
                    if start != -1 and end != -1:
                        json_str = response_text[start:end]
                        try:
                            risks = json.loads(json_str)
                            print(f"Successfully identified {len(risks)} risks using Gemini")
                            # Limit to top 5 risks
                            return risks[:5]
                        except json.JSONDecodeError:
                            print("JSON decode error with Gemini risk analysis")
                            return []
                    else:
                        print("Could not find JSON in Gemini response")
                        return []
                else:
                    print("Empty response from Gemini API")
                    return []
            else:
                print(f"Error analyzing risks with Gemini: {response.status_code} - {response.text}")
                return []
        except Exception as e:
            print(f"Error analyzing risks with Gemini: {str(e)}")
            return []
    
    def compare_documents_with_gemini(self, doc1_text: str, doc2_text: str) -> Dict:
        """
        Compare two legal documents using Gemini via Google API
        
        Args:
            doc1_text (str): First document text
            doc2_text (str): Second document text
            
        Returns:
            Dict: Comparison results including similarities and differences (concise version)
        """
        if not self.google_api_key:
            return {"error": "No Google API key available"}
            
        try:
            API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={self.google_api_key}"
            headers = {
                "Content-Type": "application/json"
            }
            
            prompt = f"""Compare these two legal documents and identify key similarities and differences.
            Return ONLY a JSON object with these fields:
            - "summary": Brief summary of both documents (max 100 characters each)
            - "similarities": Array of up to 3 key similarities (max 80 characters each)
            - "differences": Array of up to 3 key differences with explanations (max 80 characters each)
            - "recommendation": Which document is more favorable and why (max 100 characters)
            
            Document 1: {doc1_text[:500]}
            
            Document 2: {doc2_text[:500]}"""
            
            payload = {
                "contents": [{
                    "parts": [{
                        "text": prompt
                    }]
                }],
                "generationConfig": {
                    "temperature": 0.5,
                    "maxOutputTokens": 1000  # Reduced token limit for concise responses
                }
            }
            
            response = requests.post(API_URL, headers=headers, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                if "candidates" in result and len(result["candidates"]) > 0:
                    response_text = result["candidates"][0]["content"]["parts"][0]["text"]
                    # Try to extract JSON from the response
                    start = response_text.find('{')
                    end = response_text.rfind('}') + 1
                    if start != -1 and end != -1:
                        json_str = response_text[start:end]
                        try:
                            comparison = json.loads(json_str)
                            print("Successfully compared documents using Gemini")
                            return comparison
                        except json.JSONDecodeError:
                            print("JSON decode error with Gemini document comparison")
                            return {"error": "Failed to parse Gemini response"}
                    else:
                        print("Could not find JSON in Gemini response")
                        return {"error": "No valid JSON found in response"}
                else:
                    print("Empty response from Gemini API")
                    return {"error": "Empty response from Gemini"}
            else:
                print(f"Error comparing documents with Gemini: {response.status_code} - {response.text}")
                return {"error": f"Gemini API error: {response.status_code}"}
        except Exception as e:
            print(f"Error comparing documents with Gemini: {str(e)}")
            return {"error": f"Exception in Gemini comparison: {str(e)}"}
    
    def ensemble_classification(self, text: str, granite_result: dict) -> dict:
        """
        Combine classifications from multiple models for more accurate results
        
        Args:
            text (str): Document text to classify
            granite_result (dict): Classification result from Granite model
            
        Returns:
            dict: Ensemble classification result
        """
        # Get classifications from other models
        legal_bert_result = self.classify_document_with_legal_bert(text)
        
        # If we have multiple valid results, combine them
        if (isinstance(granite_result, dict) and 'type' in granite_result and 
            isinstance(legal_bert_result, dict) and 'type' in legal_bert_result):
            
            # Weighted average of confidences (Granite gets higher weight as it's specialized for legal)
            granite_confidence = granite_result.get('confidence', 0.8)
            legal_bert_confidence = legal_bert_result.get('confidence', 0.0)  # May be 0.0 if failed
            
            # If Legal-BERT failed, rely more on Granite
            if legal_bert_confidence == 0.0:
                return granite_result
            
            # Simple ensemble: if both agree, increase confidence; if they disagree, use Granite
            if granite_result['type'] == legal_bert_result['type']:
                # Both models agree, increase confidence
                combined_confidence = min(0.95, (granite_confidence + legal_bert_confidence) / 2 + 0.1)
                return {
                    "type": granite_result['type'],
                    "description": granite_result.get('description', legal_bert_result.get('description', '')),
                    "confidence": combined_confidence
                }
            else:
                # Models disagree, use Granite with slightly reduced confidence
                return {
                    "type": granite_result['type'],
                    "description": granite_result.get('description', ''),
                    "confidence": max(0.5, granite_confidence - 0.1)
                }
        
        # If only Granite worked, return it
        return granite_result if isinstance(granite_result, dict) else legal_bert_result
    
    def compare_simplifications(self, text: str, granite_simplified: str) -> dict:
        """
        Compare simplifications from different models
        
        Args:
            text (str): Original text
            granite_simplified (str): Simplification from Granite model
            
        Returns:
            dict: Comparison results with simplifications from multiple models
        """
        # Get simplification from Zephyr
        zephyr_simplified = self.simplify_text_with_zephyr(text)
        
        return {
            'granite': granite_simplified,
            'zephyr': zephyr_simplified,
            'original': text
        }
    
    def ensemble_entity_extraction(self, text: str, granite_entities: List[Dict]) -> List[Dict]:
        """
        Combine entity extraction results from multiple models
        
        Args:
            text (str): Text to analyze
            granite_entities (List[Dict]): Entities from Granite model
            
        Returns:
            List[Dict]: Combined entity results
        """
        # Get entities from Mistral
        mistral_entities = self.analyze_entities_with_mistral(text)
        
        # Combine entities, removing duplicates
        combined_entities = []
        seen_entities = set()
        
        # Add Granite entities first (higher priority)
        for entity in granite_entities:
            entity_key = (entity.get('text', '').lower(), entity.get('type', ''))
            if entity_key not in seen_entities:
                combined_entities.append(entity)
                seen_entities.add(entity_key)
        
        # Add Mistral entities
        for entity in mistral_entities:
            entity_key = (entity.get('text', '').lower(), entity.get('type', ''))
            if entity_key not in seen_entities:
                combined_entities.append(entity)
                seen_entities.add(entity_key)
        
        return combined_entities