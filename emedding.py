from openai import OpenAI
from dotenv import load_dotenv
import os 
load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL", "http://127.0.0.1:11434/v1"),
    api_key=os.getenv("API_KEY") or "ollama",
)

response=client.embeddings.create(
    model="nomic-embed-text",
    input=["I am a good Boy","Running the game"]
)

print(len(response.data[1].embedding))