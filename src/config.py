import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# IBM Granite Configuration for API access via ngrok tunnel
NGROK_URL = os.getenv('NGROK_URL', '')  # Ngrok URL for hosted IBM Granite

USE_LOCAL_MODEL = False  # Always use API model instead of local model

# Document processing settings
SUPPORTED_FORMATS = ['.pdf', '.docx', '.txt', '.png', '.jpg', '.jpeg']
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Streamlit settings
STREAMLIT_PORT = 8501

# Google API Configuration for Gemini
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY', '')