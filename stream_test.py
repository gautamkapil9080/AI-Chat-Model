import os 
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Create the Client For the Open AI 
client = OpenAI(
    base_url=os.getenv("BASE_URL", "http://127.0.0.1:11434/v1"),
    api_key=os.getenv("API_KEY") or "ollama",
)

stream=client.chat.completions.create(
    model=os.getenv("MODEL", "qwen3:4b"),
    messages=[{"role":"user","content":"What is mean by AN Api in the simple 100 words and donot give me word count at the last"}],
    stream=True
)
full_response=""

for chunk in stream:
    piece=chunk.choices[0].delta.content
    if(piece):
        print (piece,end="",flush=True) #streaming part print
        full_response+=piece


# print(response)   # full print the value 
