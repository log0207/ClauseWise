import requests
import os
from typing import List, Dict

class LegalResearchEngine:
    """Performs legal research using free APIs to find relevant case law and regulations"""
    
    def __init__(self, serpapi_key: str = None):
        """
        Initialize legal research engine
        
        Args:
            serpapi_key (str): SERP API key for legal research
        """
        self.serpapi_key = serpapi_key if serpapi_key else os.getenv('SERPAPI_KEY', '')
    
    def search_case_law(self, query: str, jurisdiction: str = "us") -> List[Dict]:
        """
        Search for relevant case law based on a legal query
        
        Args:
            query (str): Legal query to search for
            jurisdiction (str): Jurisdiction to search in (default: us)
            
        Returns:
            List[Dict]: List of relevant case law with citations (limited to top 3)
        """
        if not self.serpapi_key:
            return self._mock_case_law(query)
        
        try:
            # Using SERP API for Google Scholar search
            url = "https://serpapi.com/search"
            params = {
                "engine": "google_scholar",
                "q": f"case law {query}",
                "hl": "en",
                "api_key": self.serpapi_key
            }
            
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                if "organic_results" in data:
                    for result in data["organic_results"][:3]:  # Limit to top 3 results for concise response
                        case_info = {
                            "title": result.get("title", "")[:100],  # Limit title length
                            "citation": result.get("publication_info", {}).get("summary", "")[:80],  # Limit citation length
                            "snippet": result.get("snippet", "")[:150],  # Limit snippet length
                            "link": result.get("link", ""),
                            "related_articles": result.get("inline_links", {}).get("related_articles", "")
                        }
                        results.append(case_info)
                
                return results
            else:
                return self._mock_case_law(query)
        except Exception as e:
            print(f"Error searching case law: {str(e)}")
            return self._mock_case_law(query)
    
    def search_regulations(self, query: str, jurisdiction: str = "us") -> List[Dict]:
        """
        Search for relevant regulations based on a legal query
        
        Args:
            query (str): Legal query to search for regulations
            jurisdiction (str): Jurisdiction to search in (default: us)
            
        Returns:
            List[Dict]: List of relevant regulations (limited to top 3)
        """
        if not self.serpapi_key:
            return self._mock_regulations(query)
        
        try:
            # Using SERP API for general search on regulations
            url = "https://serpapi.com/search"
            params = {
                "engine": "google",
                "q": f"regulations {query}",
                "hl": "en",
                "api_key": self.serpapi_key
            }
            
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                if "organic_results" in data:
                    for result in data["organic_results"][:3]:  # Limit to top 3 results for concise response
                        reg_info = {
                            "title": result.get("title", "")[:100],  # Limit title length
                            "source": result.get("source", "")[:50],  # Limit source length
                            "snippet": result.get("snippet", "")[:150],  # Limit snippet length
                            "link": result.get("link", "")
                        }
                        results.append(reg_info)
                
                return results
            else:
                return self._mock_regulations(query)
        except Exception as e:
            print(f"Error searching regulations: {str(e)}")
            return self._mock_regulations(query)
    
    def _mock_case_law(self, query: str) -> List[Dict]:
        """Mock case law results for demo purposes (concise version)"""
        mock_results = [
            {
                "title": "Smith v. Jones - Contract Dispute",
                "citation": "123 F. Supp. 3d 456 (S.D.N.Y. 2023)",
                "snippet": "Court held that the non-disclosure agreement was enforceable under state law...",
                "link": "#",
                "related_articles": "#"
            },
            {
                "title": "Doe v. Corporation - Breach of Fiduciary Duty",
                "citation": "456 F.3d 789 (2d Cir. 2023)",
                "snippet": "The court found that the defendant breached their fiduciary duty to the plaintiff...",
                "link": "#",
                "related_articles": "#"
            }
        ]
        return mock_results
    
    def _mock_regulations(self, query: str) -> List[Dict]:
        """Mock regulation results for demo purposes (concise version)"""
        mock_results = [
            {
                "title": "Uniform Commercial Code - Sales",
                "source": "UCC Article 2",
                "snippet": "Article 2 of the Uniform Commercial Code governs the sale of goods...",
                "link": "#"
            },
            {
                "title": "Securities Act of 1933 - Registration Requirements",
                "source": "15 U.S.C. §§ 77a-77aa",
                "snippet": "Requires registration of securities offerings unless an exemption applies...",
                "link": "#"
            }
        ]
        return mock_results

class ComplianceChecker:
    """Checks documents for compliance with specific regulations"""
    
    def __init__(self, hf_api_key: str = None):
        """
        Initialize compliance checker
        
        Args:
            hf_api_key (str): Hugging Face API key
        """
        self.hf_api_key = hf_api_key if hf_api_key else os.getenv('HF_API_KEY', '')
    
    def check_compliance(self, document_text: str, regulation: str) -> Dict:
        """
        Check a document for compliance with a specific regulation
        
        Args:
            document_text (str): Document text to check
            regulation (str): Regulation to check against
            
        Returns:
            Dict: Compliance check results
        """
        try:
            if not self.hf_api_key:
                return self._mock_compliance_check(document_text, regulation)
            
            # Use Hugging Face model to analyze compliance
            API_URL = "https://api-inference.huggingface.co/models/facebook/bart-large-mnli"
            headers = {"Authorization": f"Bearer {self.hf_api_key}"}
            
            prompt = f"""Check if the following document complies with {regulation}.
            Document: {document_text[:1000]}
            
            Respond with a JSON object containing:
            - "compliant": true or false
            - "issues": array of specific compliance issues found
            - "recommendations": array of recommendations to achieve compliance
            """
            
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 400,
                    "temperature": 0.3,
                    "do_sample": False
                }
            }
            
            response = requests.post(API_URL, headers=headers, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    response_text = result[0].get('generated_text', '')
                    # Try to extract JSON from the response
                    start = response_text.find('{')
                    end = response_text.rfind('}') + 1
                    if start != -1 and end != -1:
                        import json
                        try:
                            compliance_result = json.loads(response_text[start:end])
                            return compliance_result
                        except json.JSONDecodeError:
                            return self._mock_compliance_check(document_text, regulation)
                    else:
                        return self._mock_compliance_check(document_text, regulation)
                else:
                    return self._mock_compliance_check(document_text, regulation)
            else:
                return self._mock_compliance_check(document_text, regulation)
        except Exception as e:
            print(f"Error checking compliance: {str(e)}")
            return self._mock_compliance_check(document_text, regulation)
    
    def _mock_compliance_check(self, document_text: str, regulation: str) -> Dict:
        """Mock compliance check for demo purposes (concise version)"""
        return {
            "compliant": False,
            "issues": [
                "Missing required disclosure statement",
                "Termination clause does not meet regulatory requirements",
                "Confidentiality period shorter than mandated minimum"
            ][:2],  # Limit to top 2 issues
            "recommendations": [
                "Add the required disclosure statement as per regulation",
                "Extend the termination notice period to 30 days",
                "Increase confidentiality period to 5 years as required"
            ][:2]  # Limit to top 2 recommendations
        }