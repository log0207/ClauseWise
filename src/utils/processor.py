import re
import PyPDF2
import docx
import io
import os

# Try to import OCR libraries, but handle if they're not available
try:
    import pytesseract
    from PIL import Image
    OCR_AVAILABLE = True
except ImportError as e:
    OCR_AVAILABLE = False
    print(f"OCR libraries not available. Install pytesseract and Pillow for image support. Error: {e}")

class DocumentProcessor:
    """Handles document text extraction from various file formats"""
    
    def extract_text(self, uploaded_file):
        """
        Extract text from uploaded file based on its extension
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            
        Returns:
            str: Extracted text from the document
        """
        # Get the file extension (make it lowercase for case-insensitive comparison)
        file_name = uploaded_file.name
        file_extension = os.path.splitext(file_name)[1].lower()
        
        if file_extension == '.pdf':
            return self._extract_pdf_text(uploaded_file)
        elif file_extension == '.docx':
            return self._extract_docx_text(uploaded_file)
        elif file_extension == '.txt':
            return self._extract_txt_text(uploaded_file)
        elif file_extension in ['.png', '.jpg', '.jpeg']:
            if OCR_AVAILABLE:
                return self._extract_image_text(uploaded_file)
            else:
                raise ValueError(f"OCR support not available. Please install pytesseract and Pillow for image processing: {file_extension}")
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
    
    def _extract_pdf_text(self, uploaded_file):
        """Extract text from PDF file"""
        try:
            # Reset file pointer to beginning
            uploaded_file.seek(0)
            pdf_reader = PyPDF2.PdfReader(uploaded_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    def _extract_docx_text(self, uploaded_file):
        """Extract text from DOCX file"""
        try:
            # Reset file pointer to beginning
            uploaded_file.seek(0)
            doc = docx.Document(io.BytesIO(uploaded_file.read()))
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            raise Exception(f"Error extracting text from DOCX: {str(e)}")
    
    def _extract_txt_text(self, uploaded_file):
        """Extract text from TXT file"""
        try:
            # Reset file pointer to beginning
            uploaded_file.seek(0)
            return uploaded_file.read().decode('utf-8')
        except Exception as e:
            raise Exception(f"Error extracting text from TXT: {str(e)}")
    
    def _extract_image_text(self, uploaded_file):
        """Extract text from image file using OCR"""
        try:
            if not OCR_AVAILABLE:
                raise Exception("OCR libraries (pytesseract and Pillow) not installed. Please install with: pip install pytesseract Pillow")
            
            # Reset file pointer to beginning
            uploaded_file.seek(0)
            
            # Open image and perform OCR
            image = Image.open(io.BytesIO(uploaded_file.read()))
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            # Check if it's a Tesseract not found error
            error_msg = str(e).lower()
            if "tesseract is not installed" in error_msg or "not in your path" in error_msg or "executable is not found" in error_msg:
                raise Exception("Tesseract OCR engine is not installed or not in your PATH. Please install Tesseract OCR on your system:\n\n"
                               "🔧 For Windows:\n"
                               "1. Download from https://github.com/UB-Mannheim/tesseract/wiki\n"
                               "2. Run the installer and select 'Add to PATH' option\n"
                               "3. Restart your terminal/command prompt\n"
                               "4. Verify installation by running: tesseract --version\n\n"
                               "🍎 For macOS:\n"
                               "1. Run 'brew install tesseract'\n"
                               "2. Restart your terminal\n\n"
                               "🐧 For Linux:\n"
                               "1. Run 'sudo apt install tesseract-ocr'\n"
                               "2. Restart your terminal\n\n"
                               "After installation, restart the application.")
            else:
                raise Exception(f"Error extracting text from image: {str(e)}")


class ClauseExtractor:
    """Extracts individual clauses from legal documents"""
    
    def __init__(self):
        # Common legal clause patterns for specific clause types
        self.clause_patterns = [
            # Confidentiality clauses
            r'(?:confidentiality|confidential|non-disclosure|nda|secrecy).*?(?:\.\s|$)',
            r'(?:disclosure|proprietary information|trade secrets).*?(?:\.\s|$)',
            
            # Termination clauses
            r'(?:termination|expires|end date|duration).*?(?:\.\s|$)',
            r'(?:cancel|rescind|void|terminate).*?(?:\.\s|$)',
            
            # Governing Law clauses
            r'(?:governing law|jurisdiction|applicable law|legal venue).*?(?:\.\s|$)',
            r'(?:court|lawsuit|litigation|dispute resolution).*?(?:\.\s|$)',
            
            # Liability clauses
            r'(?:liability|responsibility|accountable|answerable).*?(?:\.\s|$)',
            r'(?:damages|indemnification|compensation|reimbursement).*?(?:\.\s|$)',
            
            # Payment and financial clauses
            r'(?:payment|fee|compensation|remuneration|consideration).*?(?:\.\s|$)',
            r'(?:penalty|fine|forfeit|forfeiture).*?(?:\.\s|$)',
            
            # General clause patterns
            r'\d+\.\s*[A-Z][^.]*Clause[^.]*\.',
            r'\d+\.\s*[A-Z][^.]*Agreement[^.]*\.',
            r'\d+\.\s*[A-Z][^.]*Obligation[^.]*\.',
            r'\d+\.\s*[A-Z][^.]*Liability[^.]*\.',
            r'\d+\.\s*[A-Z][^.]*Termination[^.]*\.',
            r'\d+\.\s*[A-Z][^.]*Confidentiality[^.]*\.',
            r'\d+\.\s*[A-Z][^.]*Governing Law[^.]*\.',
            r'[A-Z][^.]*Clause[^.]*\d+\.',
            r'[A-Z][^.]*Agreement[^.]*\d+\.',
            r'[A-Z][^.]*Obligation[^.]*\d+\.',
            r'[A-Z][^.]*Liability[^.]*\d+\.',
            r'[A-Z][^.]*Termination[^.]*\d+\.',
            r'[A-Z][^.]*Confidentiality[^.]*\d+\.',
            r'[A-Z][^.]*Governing Law[^.]*\d+\.',
        ]
        
        # Pattern for sentence-based clause extraction as fallback
        self.sentence_pattern = r'([A-Z][^.!?]*[.!?])'
    
    def extract_clauses(self, text):
        """
        Extract clauses from legal document text
        
        Args:
            text (str): Legal document text
            
        Returns:
            list: List of extracted clauses (limited to top 15 most relevant)
        """
        # Clean the text
        text = self._clean_text(text)
        
        # Try pattern-based extraction first
        clauses = self._extract_by_patterns(text)
        
        # If no clauses found, use sentence-based extraction
        if not clauses:
            clauses = self._extract_by_sentences(text)
        
        # Filter out very short clauses and duplicates
        filtered_clauses = []
        seen = set()
        for clause in clauses:
            cleaned_clause = clause.strip()
            if len(cleaned_clause) > 20 and cleaned_clause not in seen:
                filtered_clauses.append(cleaned_clause)
                seen.add(cleaned_clause)
        
        # Limit to top 15 most relevant clauses to reduce processing
        return filtered_clauses[:15]
    
    def _clean_text(self, text):
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove extra newlines
        text = re.sub(r'\n+', '\n', text)
        return text.strip()
    
    def _extract_by_patterns(self, text):
        """Extract clauses using predefined patterns"""
        clauses = []
        
        for pattern in self.clause_patterns:
            # Use re.DOTALL to match across multiple lines
            matches = re.findall(pattern, text, re.IGNORECASE | re.DOTALL)
            clauses.extend(matches)
        
        return clauses
    
    def _extract_by_sentences(self, text):
        """Extract clauses by splitting text into sentences"""
        sentences = re.findall(self.sentence_pattern, text)
        
        # Group sentences into clauses (every 3-5 sentences)
        clauses = []
        for i in range(0, len(sentences), 4):
            clause = ' '.join(sentences[i:i+4])
            clauses.append(clause)
        
        return clauses


class ClauseSimplifier:
    """Simplifies legal clauses into plain language"""
    
    def __init__(self, granite_analyzer):
        """
        Initialize clause simplifier
        
        Args:
            granite_analyzer: GraniteAnalyzer instance
        """
        self.granite_analyzer = granite_analyzer
    
    def simplify_clauses(self, clauses):
        """
        Simplify a list of legal clauses
        
        Args:
            clauses (list): List of clause strings
            
        Returns:
            list: List of simplified clause strings
        """
        simplified_clauses = []
        
        for clause in clauses:
            try:
                # Simplify clause using Granite
                simplified = self.granite_analyzer.simplify_text(clause)
                simplified_clauses.append(simplified)
            except Exception as e:
                # If Granite fails, return original clause
                print(f"Error simplifying clause: {str(e)}")
                simplified_clauses.append(clause)
        
        return simplified_clauses
    
    def _basic_simplification(self, clause):
        """
        Basic clause simplification using rule-based approach
        (Fallback when Granite is not available)
        
        Args:
            clause (str): Legal clause to simplify
            
        Returns:
            str: Simplified clause
        """
        # This is a placeholder for a more sophisticated rule-based simplification
        # In a real implementation, you would have more complex rules here
        simplified = clause
        
        # Replace complex legal terms with simpler ones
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
        
        for complex_term, simple_term in replacements.items():
            simplified = simplified.replace(complex_term, simple_term)
            simplified = simplified.replace(complex_term.capitalize(), simple_term)
        
        return simplified