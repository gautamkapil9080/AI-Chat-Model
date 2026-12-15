import os 
from types import SimpleNamespace
from openai import OpenAI
from dotenv import load_dotenv
from tools import Tools
load_dotenv()


client = OpenAI(
    base_url=os.getenv("BASE_URL", "http://127.0.0.1:11434/v1"),
    api_key=os.getenv("API_KEY") or "ollama",
)

stream=client.chat.completions.create(
    model=os.getenv("MODEL", "qwen3:4b"),
    messages=[{"role":"user","content":"What is Weahter Of Pune "}],
    tools=Tools,
    stream=True
)
full_response=""
calls={} #index will be key->tool can be built 



for chunk in stream:
    if not chunk.choices:
        continue

    delta=chunk.choices[0].delta
    for tc  in (delta.tool_calls or []):

        # if the tool call is availabile in dictionary then assigened else createed new one
        obj=calls.setdefault(
            tc.index,SimpleNamespace(id=None,function=SimpleNamespace(name="",argumnets=""))
        )

        if tc.id:
            obj.id=tc.id
        if tc.function and tc.function.name:
            obj.function.name+=tc.function.name
        if tc.function and tc.function.arguments:
            obj.function.arguments+=tc.function.arguments

calls_list=[]
for key in sorted(calls):
    calls_list.append(calls[key])


