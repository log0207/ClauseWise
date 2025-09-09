import streamlit as st
import os
import sys
import json
import time
from datetime import datetime

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Import our utilities
from utils.processor import DocumentProcessor, ClauseExtractor, ClauseSimplifier
from utils.Analyzer import GraniteAnalyzer, EntityExtractor, DocumentClassifier
from utils.MultiModelAnalyzer import MultiModelAnalyzer
from utils.ui_components import *
from utils.legal_research import LegalResearchEngine, ComplianceChecker
import config

def main():
    st.set_page_config(
        page_title="ClauseWise - Legal Document Analyzer",
        page_icon="⚖️",
        layout="wide"
    )
    
    # Clean CSS with minimal styling
    st.markdown("""
    <style>
    /* Import clean font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap');
    
    .main {
        font-family: 'Inter', sans-serif;
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
        color: white;
        padding: 2rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        text-align: center;
    }
    
    .main-header h1 {
        font-size: 2.5rem;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    
    .main-header p {
        font-size: 1.1rem;
        opacity: 0.9;
        max-width: 800px;
        margin: 0 auto;
    }
    
    /* Card styling */
    .card {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    
    .feature-card {
        background: #f8fafc;
        border-left: 4px solid #3b82f6;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 6px;
    }
    
    /* Stats cards */
    .stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 1rem;
        margin: 1rem 0;
    }
    
    .stat-card {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
    }
    
    /* Badge styling */
    .badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 16px;
        font-size: 0.8rem;
        font-weight: 500;
        margin: 2px;
    }
    
    .badge-indian {
        background-color: #fbbf24;
        color: #92400e;
    }
    
    .badge-ocr {
        background-color: #ef4444;
        color: white;
    }
    
    .badge-beginner {
        background-color: #8b5cf6;
        color: white;
    }
    
    /* File upload area */
    .upload-area {
        border: 2px dashed #d1d5db;
        border-radius: 8px;
        padding: 2rem;
        text-align: center;
        background: #f9fafb;
        margin: 1rem 0;
        transition: all 0.2s;
    }
    
    .upload-area:hover {
        border-color: #3b82f6;
        background: #eff6ff;
    }
    
    /* Risk cards */
    .risk-high {
        background: #fef2f2;
        border-left: 4px solid #ef4444;
    }
    
    .risk-medium {
        background: #fffbeb;
        border-left: 4px solid #f59e0b;
    }
    
    .risk-low {
        background: #f0fdf4;
        border-left: 4px solid #10b981;
    }
    
    /* Remove default Streamlit styling that causes bars */
    .block-container {
        padding-top: 1rem;
    }
    
    /* Clean up sidebar */
    .css-1d391kg {
        background-color: #f8fafc;
    }
    
    /* Remove extra margins and padding that create visual bars */
    .element-container {
        margin-bottom: 0 !important;
    }
    
    .stMarkdown > div {
        margin-bottom: 0;
    }
    
    /* Clean button styling */
    .stButton > button {
        background: #3b82f6;
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        transition: background-color 0.2s;
    }
    
    .stButton > button:hover {
        background: #2563eb;
    }
    
    /* Clean tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        border-bottom: 1px solid #e5e7eb;
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 0.75rem 1.5rem;
        font-weight: 500;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Clean header
    st.markdown("""
    <div class="main-header">
        <h1>⚖️ ClauseWise</h1>
        <p>AI-powered legal document analysis for lawyers, businesses, and individuals</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize components
    document_processor = DocumentProcessor()
    granite_analyzer = GraniteAnalyzer()
    
    # API keys
    anthropic_api_key = os.getenv('ANTHROPIC_API_KEY', '')
    google_api_key = os.getenv('GOOGLE_API_KEY', '')
    hf_api_key = os.getenv('HF_API_KEY', '')
    serpapi_key = os.getenv('SERPAPI_KEY', '')
    
    multi_analyzer = MultiModelAnalyzer(
        hf_api_key=hf_api_key, 
        anthropic_api_key=anthropic_api_key, 
        google_api_key=google_api_key
    )
    legal_research = LegalResearchEngine(serpapi_key=serpapi_key)
    compliance_checker = ComplianceChecker(hf_api_key=hf_api_key)
    
    # Sidebar
    with st.sidebar:
        st.header("About ClauseWise")
        st.markdown("Upload legal documents for AI-powered analysis, clause extraction, and risk assessment.")
        
        # API Status
        if granite_analyzer.api_available:
            st.success("✅ IBM Granite Connected")
        else:
            st.warning("⚠️ Using Fallback Methods")
        
        if anthropic_api_key:
            st.success("✅ Claude API Connected")
        
        if google_api_key:
            st.success("✅ Gemini API Connected")
        
        st.markdown("---")
        
        # Features
        st.markdown("**Key Features:**")
        features = [
            "🔍 Clause Extraction",
            "🧠 Multi-AI Analysis", 
            "📝 Language Simplification",
            "🏷️ Document Classification",
            "⚠️ Risk Assessment",
            "📊 Document Comparison",
            "🔎 Legal Research",
            "📋 Compliance Checking",
            "🖼️ OCR Support"
        ]
        for feature in features:
            st.markdown(f"- {feature}")
        
        st.markdown("---")
        st.markdown("**Supported Formats:** PDF, DOCX, TXT, PNG, JPG")
    
    # Main tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📄 Document Analysis", 
        "📊 Document Comparison", 
        "⚖️ Legal Research", 
        "⚙️ Settings"
    ])
    
    with tab1:
        st.header("Document Analysis")
        
        # File uploader with clean styling
        st.markdown('<div class="upload-area">', unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Upload a legal document to analyze",
            type=config.SUPPORTED_FORMATS,
            help="Supports PDF, DOCX, TXT, and image files with OCR"
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Options
        col1, col2, col3 = st.columns(3)
        with col1:
            beginner_mode = st.checkbox("🎯 Beginner Mode", help="Simplified view")
        with col2:
            risk_assessment = st.checkbox("⚠️ Risk Assessment", help="Requires Claude/Gemini API")
        with col3:
            compliance_check = st.checkbox("📋 Compliance Check")
        
        if compliance_check:
            regulation = st.text_input("Regulation to check:", value="GDPR")
        
        if uploaded_file:
            analyze_document(
                uploaded_file, document_processor, granite_analyzer, 
                multi_analyzer, compliance_checker, beginner_mode, 
                risk_assessment, compliance_check, 
                regulation if compliance_check else None,
                anthropic_api_key, google_api_key
            )
    
    with tab2:
        st.header("Document Comparison")
        st.markdown("Compare two legal documents to identify similarities and differences.")
        
        col1, col2 = st.columns(2)
        with col1:
            doc1 = st.file_uploader("First Document", type=config.SUPPORTED_FORMATS, key="doc1")
        with col2:
            doc2 = st.file_uploader("Second Document", type=config.SUPPORTED_FORMATS, key="doc2")
        
        if doc1 and doc2 and (anthropic_api_key or google_api_key):
            if st.button("Compare Documents"):
                compare_documents(doc1, doc2, document_processor, multi_analyzer, google_api_key)
        elif doc1 and doc2:
            st.info("Document comparison requires Claude or Gemini API.")
    
    with tab3:
        st.header("Legal Research & Compliance")
        
        # Legal Research
        st.subheader("🔍 Legal Research")
        col1, col2 = st.columns([3, 1])
        with col1:
            research_query = st.text_input("Research query:", value="contract dispute resolution")
        with col2:
            jurisdiction = st.selectbox("Jurisdiction:", ["us", "uk", "ca", "au", "in"])
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Search Case Law") and research_query:
                search_case_law(legal_research, research_query, jurisdiction)
        with col2:
            if st.button("Search Regulations") and research_query:
                search_regulations(legal_research, research_query, jurisdiction)
        
        st.markdown("---")
        
        # Compliance Check
        st.subheader("📋 Standalone Compliance Check")
        compliance_doc = st.file_uploader("Document for compliance check", type=config.SUPPORTED_FORMATS, key="compliance_doc")
        compliance_regulation = st.text_input("Regulation:", value="GDPR")
        
        if compliance_doc and st.button("Check Compliance"):
            check_compliance(compliance_doc, compliance_regulation, document_processor, compliance_checker)
    
    with tab4:
        st.header("API Settings")
        st.markdown("Configure your API keys for enhanced features.")
        
        with st.form("api_settings"):
            new_hf_key = st.text_input("Hugging Face API Key", type="password", value=hf_api_key)
            new_anthropic_key = st.text_input("Anthropic API Key", type="password", value=anthropic_api_key)
            new_google_key = st.text_input("Google API Key", type="password", value=google_api_key)
            new_serpapi_key = st.text_input("SERP API Key", type="password", value=serpapi_key)
            
            if st.form_submit_button("Save API Keys"):
                st.success("API keys would be saved in production environment")
                st.info("Note: Keys need to be re-entered when restarting the application in this demo.")

def analyze_document(uploaded_file, document_processor, granite_analyzer, multi_analyzer, 
                    compliance_checker, beginner_mode, risk_assessment, compliance_check, 
                    regulation, anthropic_api_key, google_api_key):
    """Analyze a single document"""
    try:
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Step 1: Extract text
        status_text.text("Extracting text from document...")
        progress_bar.progress(20)
        text = document_processor.extract_text(uploaded_file)
        
        # Step 2: Extract clauses
        status_text.text("Identifying clauses...")
        progress_bar.progress(40)
        clause_extractor = ClauseExtractor()
        clauses = clause_extractor.extract_clauses(text)
        
        # Step 3: Entity extraction
        status_text.text("Analyzing entities...")
        progress_bar.progress(60)
        entity_extractor = EntityExtractor(granite_analyzer)
        entities = entity_extractor.extract_entities(clauses)
        
        # Step 4: Simplification
        status_text.text("Simplifying legal language...")
        progress_bar.progress(80)
        clause_simplifier = ClauseSimplifier(granite_analyzer)
        simplified_clauses = clause_simplifier.simplify_clauses(clauses)
        
        # Step 5: Classification
        status_text.text("Classifying document...")
        progress_bar.progress(90)
        document_classifier = DocumentClassifier(granite_analyzer)
        document_type = document_classifier.classify_document(text)
        
        # Step 6: Risk assessment
        risks = []
        if risk_assessment and (anthropic_api_key or google_api_key):
            status_text.text("Assessing legal risks...")
            progress_bar.progress(95)
            if google_api_key:
                risks = multi_analyzer.analyze_risks_with_gemini(text)
            else:
                risks = multi_analyzer.analyze_risks_with_claude(text)
        
        # Step 7: Compliance check
        compliance_result = None
        if compliance_check and regulation:
            status_text.text(f"Checking compliance with {regulation}...")
            compliance_result = compliance_checker.check_compliance(text, regulation)
        
        progress_bar.progress(100)
        status_text.text("Analysis complete!")
        time.sleep(1)
        
        # Clear progress indicators
        progress_bar.empty()
        status_text.empty()
        
        # Display results
        if beginner_mode:
            display_beginner_results(clauses, entities, simplified_clauses, document_type, 
                                   uploaded_file, risks, compliance_result, regulation)
        else:
            display_detailed_results(clauses, entities, simplified_clauses, document_type, 
                                   uploaded_file, risks, compliance_result, regulation)
        
    except Exception as e:
        st.error(f"Error processing document: {str(e)}")

def display_beginner_results(clauses, entities, simplified_clauses, document_type, 
                           uploaded_file, risks, compliance_result, regulation):
    """Display simplified results for beginners"""
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📋 Document Summary")
    
    # Document type
    doc_type = document_type.get("type", "Unknown") if isinstance(document_type, dict) else document_type
    st.markdown(f"**Document Type:** {doc_type}")
    
    # Key statistics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Clauses Found", len(clauses))
    with col2:
        total_entities = sum(len(entity_list) for entity_list in entities if entity_list)
        st.metric("Key Terms", total_entities)
    with col3:
        if risks:
            high_risks = len([r for r in risks if r.get("severity") == "high"])
            st.metric("High Risks", high_risks)
    
    # Key obligations (limit to 3 and highlight keywords)
    if simplified_clauses:
        st.markdown("**Key Obligations (Simplified):**")
        for i, clause in enumerate(simplified_clauses[:3]):
            # Highlight important keywords in simplified clauses
            highlighted_clause = highlight_keywords(clause)
            st.markdown(f"{i+1}. {highlighted_clause}", unsafe_allow_html=True)
        if len(simplified_clauses) > 3:
            st.info(f"... and {len(simplified_clauses) - 3} more obligations")
    
    # Risk summary (limit to 2 high priority risks)
    if risks:
        st.markdown("**Risk Summary:**")
        # Sort risks by severity (high > medium > low)
        sorted_risks = sorted(risks, key=lambda x: {"high": 3, "medium": 2, "low": 1}.get(x.get("severity", "low"), 1), reverse=True)
        for risk in sorted_risks[:2]:  # Show only top 2 risks
            risk_card(risk)
    
    st.markdown('</div>', unsafe_allow_html=True)

def display_detailed_results(clauses, entities, simplified_clauses, document_type, 
                           uploaded_file, risks, compliance_result, regulation):
    """Display detailed analysis results with concise information"""
    # Document statistics
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📊 Document Analysis")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        doc_type = document_type.get("type", "Unknown") if isinstance(document_type, dict) else document_type
        st.metric("Document Type", doc_type)
    with col2:
        st.metric("Clauses", len(clauses))
    with col3:
        total_entities = sum(len(entity_list) for entity_list in entities if entity_list)
        st.metric("Entities", total_entities)
    with col4:
        st.metric("File Type", os.path.splitext(uploaded_file.name)[1].upper())
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Key clauses and simplification (limit to 5 most important)
    if clauses:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("📋 Key Clause Analysis")
        
        # Show only top 5 clauses instead of all
        for i, (clause, simplified, ents) in enumerate(zip(clauses, simplified_clauses, entities)):
            if i >= 5:  # Limit to 5 clauses
                break
                
            st.markdown(f"**Clause {i+1}:**")
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("*Original:*")
                # Show only first 200 characters of original clause
                original_preview = clause[:200] + "..." if len(clause) > 200 else clause
                highlighted_original = highlight_keywords(original_preview)
                st.info(highlighted_original, unsafe_allow_html=True)
            with col2:
                st.markdown("*Simplified:*")
                simplified_preview = simplified[:200] + "..." if len(simplified) > 200 else simplified
                highlighted_simplified = highlight_keywords(simplified_preview)
                st.success(highlighted_simplified, unsafe_allow_html=True)
            
            if ents:
                st.markdown("*Key Entities:*")
                # Limit entities to first 3
                entity_text = ", ".join([e.get('text', str(e)) if isinstance(e, dict) else str(e) for e in ents[:3]])
                st.caption(entity_text)
            
            if i < min(4, len(clauses) - 1):  # Add divider except after last item
                st.divider()
        
        # Show count of remaining clauses if there are more
        if len(clauses) > 5:
            st.info(f"Showing 5 of {len(clauses)} clauses. Expand to see all.")
            with st.expander("View All Clauses"):
                for i, (clause, simplified, ents) in enumerate(zip(clauses, simplified_clauses, entities)):
                    if i < 5:  # Skip already shown clauses
                        continue
                        
                    st.markdown(f"**Clause {i+1}:**")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("*Original:*")
                        original_preview = clause[:200] + "..." if len(clause) > 200 else clause
                        highlighted_original = highlight_keywords(original_preview)
                        st.info(highlighted_original, unsafe_allow_html=True)
                    with col2:
                        st.markdown("*Simplified:*")
                        simplified_preview = simplified[:200] + "..." if len(simplified) > 200 else simplified
                        highlighted_simplified = highlight_keywords(simplified_preview)
                        st.success(highlighted_simplified, unsafe_allow_html=True)
                    
                    if ents:
                        st.markdown("*Key Entities:*")
                        entity_text = ", ".join([e.get('text', str(e)) if isinstance(e, dict) else str(e) for e in ents[:3]])
                        st.caption(entity_text)
                    
                    if i < len(clauses) - 1:
                        st.divider()
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Risk assessment (limit to 3 high priority risks)
    if risks:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("⚠️ Key Risk Assessment")
        
        # Sort risks by severity
        sorted_risks = sorted(risks, key=lambda x: {"high": 3, "medium": 2, "low": 1}.get(x.get("severity", "low"), 1), reverse=True)
        
        # Show only top 3 risks
        for risk in sorted_risks[:3]:
            risk_card(risk)
        
        # Show count of remaining risks if there are more
        if len(risks) > 3:
            st.info(f"Showing 3 of {len(risks)} identified risks.")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Compliance results (concise view)
    if compliance_result:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("📋 Compliance Analysis")
        
        compliant = compliance_result.get("compliant", False)
        if compliant:
            st.success(f"✅ Document is compliant with {regulation}")
        else:
            st.error(f"❌ Document is NOT compliant with {regulation}")
        
        issues = compliance_result.get("issues", [])
        if issues:
            st.markdown("**Key Issues Found:**")
            # Limit to 3 most important issues
            for issue in issues[:3]:
                highlighted_issue = highlight_keywords(issue)
                st.markdown(f"• {highlighted_issue}", unsafe_allow_html=True)
            if len(issues) > 3:
                st.info(f"... and {len(issues) - 3} more issues")
        
        recommendations = compliance_result.get("recommendations", [])
        if recommendations:
            st.markdown("**Key Recommendations:**")
            # Limit to 3 most important recommendations
            for rec in recommendations[:3]:
                highlighted_rec = highlight_keywords(rec)
                st.markdown(f"• {highlighted_rec}", unsafe_allow_html=True)
            if len(recommendations) > 3:
                st.info(f"... and {len(recommendations) - 3} more recommendations")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Export options
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📤 Export Results")
    
    analysis_data = {
        "document_name": uploaded_file.name,
        "document_type": document_type,
        "clauses": list(zip(clauses, simplified_clauses)),
        "entities": entities,
        "risks": risks,
        "compliance": compliance_result,
        "analysis_date": datetime.now().isoformat()
    }
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("📄 Download JSON Report"):
            json_data = json.dumps(analysis_data, indent=2)
            st.download_button(
                "Download Report",
                json_data,
                file_name=f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    
    with col2:
        if st.button("📋 Download Summary"):
            summary = f"""ClauseWise Analysis Report
Document: {uploaded_file.name}
Type: {doc_type}
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Clauses: {len(clauses)}
Entities: {total_entities}
"""
            st.download_button(
                "Download Summary",
                summary,
                file_name=f"summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
    
    st.markdown('</div>', unsafe_allow_html=True)

def compare_documents(doc1, doc2, document_processor, multi_analyzer, google_api_key):
    """Compare two documents"""
    try:
        with st.spinner("Comparing documents..."):
            doc1_text = document_processor.extract_text(doc1)
            doc2_text = document_processor.extract_text(doc2)
            
            if google_api_key:
                result = multi_analyzer.compare_documents_with_gemini(doc1_text, doc2_text)
            else:
                result = multi_analyzer.compare_documents_with_claude(doc1_text, doc2_text)
            
            if "error" not in result:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.subheader("📊 Document Comparison Results")
                
                st.markdown("**Summary:**")
                st.write(result.get("summary", "No summary available"))
                
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Similarities:**")
                    for similarity in result.get("similarities", []):
                        st.markdown(f"• {similarity}")
                
                with col2:
                    st.markdown("**Differences:**")
                    for difference in result.get("differences", []):
                        st.markdown(f"• {difference}")
                
                st.markdown("**Recommendation:**")
                st.info(result.get("recommendation", "No recommendation available"))
                
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.error(f"Error: {result['error']}")
    except Exception as e:
        st.error(f"Error comparing documents: {str(e)}")

def search_case_law(legal_research, query, jurisdiction):
    """Search for case law"""
    try:
        with st.spinner("Searching case law..."):
            results = legal_research.search_case_law(query, jurisdiction)
            
            if results:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.subheader("📚 Case Law Results")
                
                for result in results:
                    st.markdown(f"**{result['title']}**")
                    st.markdown(f"*Citation:* {result['citation']}")
                    st.markdown(result['snippet'])
                    if result['link'] != "#":
                        st.markdown(f"[Read more]({result['link']})")
                    st.divider()
                
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.info("No case law results found.")
    except Exception as e:
        st.error(f"Error searching case law: {str(e)}")

def search_regulations(legal_research, query, jurisdiction):
    """Search for regulations"""
    try:
        with st.spinner("Searching regulations..."):
            results = legal_research.search_regulations(query, jurisdiction)
            
            if results:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.subheader("📋 Regulation Results")
                
                for result in results:
                    st.markdown(f"**{result['title']}**")
                    st.markdown(f"*Source:* {result['source']}")
                    st.markdown(result['snippet'])
                    if result['link'] != "#":
                        st.markdown(f"[Read more]({result['link']})")
                    st.divider()
                
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.info("No regulation results found.")
    except Exception as e:
        st.error(f"Error searching regulations: {str(e)}")

def check_compliance(compliance_doc, regulation, document_processor, compliance_checker):
    """Check document compliance"""
    try:
        with st.spinner(f"Checking compliance with {regulation}..."):
            text = document_processor.extract_text(compliance_doc)
            result = compliance_checker.check_compliance(text, regulation)
            
            if result:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.subheader(f"📋 Compliance with {regulation}")
                
                compliant = result.get("compliant", False)
                if compliant:
                    st.success("✅ Document is compliant")
                else:
                    st.error("❌ Document is NOT compliant")
                
                issues = result.get("issues", [])
                if issues:
                    st.markdown("**Issues Found:**")
                    for issue in issues:
                        st.markdown(f"• {issue}")
                
                recommendations = result.get("recommendations", [])
                if recommendations:
                    st.markdown("**Recommendations:**")
                    for rec in recommendations:
                        st.markdown(f"• {rec}")
                
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.info("No compliance results available.")
    except Exception as e:
        st.error(f"Error checking compliance: {str(e)}")

def highlight_keywords(text):
    """Highlight important legal keywords in the text"""
    if not isinstance(text, str):
        return str(text)
        
    # Common legal keywords to highlight
    keywords = [
        "confidential", "disclosure", "secrecy", "nda", "termination", 
        "liability", "indemnification", "warranty", "obligation", 
        "payment", "deadline", "penalty", "breach", "dispute", 
        "jurisdiction", "governing law", "notice", "assignment", 
        "amendment", "severability", "entire agreement", "force majeure",
        "party", "parties", "contract", "agreement", "shall", "must",
        "will", "may", "can", "should", "comply", "compliance"
    ]
    
    highlighted_text = text
    for keyword in keywords:
        # Case insensitive replacement with bold highlighting
        import re
        highlighted_text = re.sub(
            f'({keyword})', 
            r'<span style="background-color: #ffeb3b; font-weight: bold;">\1</span>', 
            highlighted_text, 
            flags=re.IGNORECASE
        )
    
    return highlighted_text

if __name__ == "__main__":
    main()