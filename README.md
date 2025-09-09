# ClauseWise - AI-Powered Legal Document Analyzer

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.12.0%2B-red)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

ClauseWise is an AI-powered legal document analysis application that helps lawyers, businesses, and individuals extract, analyze, and understand complex legal documents. With support for multiple file formats and advanced AI capabilities, ClauseWise simplifies legal document review and risk assessment.

## 🌟 Key Features

- **Multi-format Document Support**: Process PDF, DOCX, TXT, and image files (with OCR)
- **Clause Extraction**: Automatically identify and extract key legal clauses
- **Plain Language Translation**: Convert complex legal jargon into simple, understandable language
- **Risk Assessment**: Identify potential legal risks and provide mitigation recommendations
- **Document Classification**: Categorize documents into types (NDA, Employment Contract, etc.)
- **Document Comparison**: Compare two legal documents for similarities and differences
- **Legal Research**: Search for relevant case law and regulations
- **Compliance Checking**: Verify documents against specific regulatory requirements
- **Entity Extraction**: Identify key parties, dates, and legal terms
- **Export Capabilities**: Download analysis results in JSON or text format

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Tesseract OCR (for image processing support)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/your-username/clausewise.git
cd clausewise
```

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

3. Install Tesseract OCR (for image processing):
   - **Windows**: Download from [Tesseract at UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki)
   - **macOS**: `brew install tesseract`
   - **Linux**: `sudo apt install tesseract-ocr`

### Configuration

1. Create a `.env` file in the root directory based on the provided `.env.example`:
```env
# Hugging Face API Credentials (For IBM Granite)
HF_API_KEY=your_huggingface_api_key_here

# Google API Credentials (For Gemini)
GOOGLE_API_KEY=your_google_api_key_here

# SERP API Credentials (For Legal Research)
SERPAPI_KEY=your_serpapi_key_here

# Use API model instead of local model
USE_LOCAL_MODEL=False
```

2. API Keys (Optional but recommended for full functionality):
   - [Hugging Face API Key](https://huggingface.co/settings/tokens)
   - [Google Gemini API Key](https://makersuite.google.com/app/apikey)
   - [SERP API Key](https://serpapi.com/)

### Running the Application

```bash
streamlit run src/app.py
```

The application will be available at `http://localhost:8501` in your web browser.

## 📁 Project Structure

```
clausewise/
├── src/
│   ├── app.py                 # Main Streamlit application
│   ├── config.py              # Configuration settings
│   ├── utils/
│   │   ├── processor.py       # Document processing and clause extraction
│   │   ├── Analyzer.py        # IBM Granite analyzer and entity extraction
│   │   ├── MultiModelAnalyzer.py  # Integration with multiple AI models
│   │   ├── legal_research.py  # Legal research and compliance checking
│   │   └── ui_components.py   # UI components and styling
├── sample_contract.txt        # Sample legal document
├── sample_legal_doc.txt       # Sample legal document
├── sample_ndas.txt            # Sample NDA document
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables (not in repo)
└── README.md                  # This file
```

## 🧠 AI Models and APIs

ClauseWise integrates with multiple AI services to provide comprehensive analysis:

- **IBM Granite**: Hosted via ngrok for core NLP tasks
- **Google Gemini**: For advanced analysis, risk assessment, and document comparison
- **Hugging Face Models**: Legal-BERT for compliance checking
- **SERP API**: For legal research capabilities

## 📄 Supported Document Types

- **Non-Disclosure Agreements (NDA)**
- **Employment Contracts**
- **Lease Agreements**
- **Service Agreements**
- **Purchase Agreements**
- **Indian Legal Documents** (Sale Deed, Gift Deed, Will, Power of Attorney, Partnership Deed, Rent Agreement)
- **General Legal Documents**

## 🔧 Usage

1. **Document Analysis**:
   - Upload a legal document using the file uploader
   - Select analysis options (Beginner Mode, Risk Assessment, Compliance Check)
   - View extracted clauses, simplified language, and identified risks

2. **Document Comparison**:
   - Upload two documents to compare
   - View similarities, differences, and recommendations

3. **Legal Research**:
   - Enter a legal query to search for relevant case law or regulations
   - Filter results by jurisdiction

4. **Compliance Checking**:
   - Upload a document and specify a regulation to check against
   - View compliance status and recommendations

## 🎯 Optimization Features

- **Concise Responses**: Limited API responses to essential information
- **Keyword Highlighting**: Important legal terms are highlighted for quick identification
- **Performance Optimization**: Reduced redundant API calls and processing
- **Responsive UI**: Clean, modern interface with tab-based navigation

## 🛡️ Security

- All API keys are stored in environment variables
- No document data is stored on servers (processing is done locally)
- Secure communication with AI services via HTTPS

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- IBM Granite for NLP capabilities
- Google Gemini for advanced AI analysis
- Hugging Face for open-source models
- Streamlit for the web framework
- PyPDF2, python-docx, and pytesseract for document processing

## 📞 Support

For support, please open an issue on the GitHub repository or contact the maintainers.