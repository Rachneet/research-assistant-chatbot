import os
from dotenv import load_dotenv
load_dotenv()

# Whether to use MongoDB or not
USE_MONGO = True

# MongoDB configuration
MONGO_USER = os.getenv("MONGO_USER", "root")
MONGO_PASS = os.getenv("MONGO_PASS", "root")
MONGO_HOST = os.getenv('MONGO_HOST', 'localhost')
MONGO_PORT = int(os.getenv('MONGO_PORT', '27017'))

# model name for Hugging Face endpoint
# better models: Qwen/Qwen2.5-14B-Instruct or any higher parameter model or closed-source model
# efficient models: mistralai/Mistral-7B-Instruct-v0.3, meta-llama/Llama-3.1-8B-Instruct, Qwen/Qwen3-4B
# Qwen/Qwen3-4B is a good balance between performance and cost
MODEL_NAME = "Qwen/Qwen3-4B"

# Hugging Face API token
HUGGINGFACE_API_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN", "")
# Comet API key for experiment tracking
COMET_API_KEY = os.getenv("COMET_API_KEY", "")
