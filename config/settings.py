import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")
# API_URL = "https://api.openai.com/v1/chat/completions"
API_URL = os.getenv("API_URL")
FUNCTIONS_KEY = os.getenv("FUNCTIONS_KEY")
#BACKEND_URL = "https://pollo-functions-staging.azurewebsites.net/api/GetOrder"
ACCOUNT_QUERY_URL = os.getenv("ACCOUNT_QUERY_URL")
ACCOUNT_QUERY_USERNAME = os.getenv("ACCOUNT_QUERY_USERNAME")
ACCOUNT_QUERY_PASSWORD = os.getenv("ACCOUNT_QUERY_PASSWORD")
BACKEND_URL = os.getenv("BACKEND_URL")
