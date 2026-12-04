import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

def get_chat_model():
    
    api_key = os.getenv("OPENAI_API_KEY")
    model_name = os.getenv("MODEL_NAME")
    model_provider = os.getenv("MODEL_PROVIDER")

    if not api_key or not model_name or not model_provider:
        raise ValueError("Missing Model configurations.")
    chat_model = init_chat_model(
        model = model_name,
        model_provider = model_provider,
        api_key = api_key,
        temperature = 0
    )
    return chat_model
