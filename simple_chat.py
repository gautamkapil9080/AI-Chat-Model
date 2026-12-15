from openai import OpenAI
from dotenv import load_dotenv
import os
from pathlib import Path
from tools import Tools, FUNCTION_NAME_TO_FUNCTION_MAP
from utils.utility import debugTool
from tools import runTool
import json 
from types import SimpleNamespace



# Load the project settings from the .env file beside this script.
env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)


# Ollama does not validate this key, but the OpenAI Python client requires
# a non-empty api_key when it is created.
client = OpenAI(
    base_url=os.getenv("BASE_URL", "http://127.0.0.1:11434/v1"),
    api_key=os.getenv("API_KEY") or "ollama",
)

messages=[]
# Creating the list of the message for the Role and Behaviours and the context.
maxStep=5

messages.append({
    "role":"system",
    "content":"You are a Humble Assistant,"
    "Answer the general question(programming,scienece,advice) from your knowledge "
    "Use a tool when the user ask for Current Time,the weather, or thier city"
    "Keep the answer under 100 words"
})

# Convert collected tool calls to the format expected in the message history.

def build_tool_calls_payload(tool_calls):
     payload=[]
     for tool_call in tool_calls:
          tool_call_dict={
               "id":tool_call.id,
               "type":"function",
               "function":{
                    "name":tool_call.function.name,
                    "arguments":tool_call.function.arguments,
               },
          }
          payload.append(tool_call_dict)

     return payload

# Stream assistant text and collect any tool calls.

def stream_chat(history):
    stream=client.chat.completions.create(
            model=os.getenv("MODEL", "qwen3:4b"),
            messages=history,
            tools=Tools,
            stream=True
    )

    full_response= ""
    calls={}
    labeled_printed=False

     #Streaming Started From this 
    try:
        for chunk in stream:
            if not chunk.choices:
                continue

            delta = chunk.choices[0].delta

            if delta.content:
                if not labeled_printed:
                    print("Assistant:", end="", flush=True)
                    labeled_printed = True

                print(delta.content, end="", flush=True)
                full_response += delta.content

            # Tool calls arrive as partial deltas, so collect them from every chunk.
            for tc in (delta.tool_calls or []):
                obj = calls.setdefault(
                    tc.index,
                    SimpleNamespace(
                        id=None,
                        type="function",
                        function=SimpleNamespace(name="", arguments=""),
                    ),
                )

                if tc.id:
                    obj.id = tc.id
                if tc.function and tc.function.name:
                    obj.function.name += tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments

    except KeyboardInterrupt:
        print("\n {Stopped By you}")
        calls={}
    
    if labeled_printed:
         print()

    calls_list=[]
    for key in sorted(calls):
        calls_list.append(calls[key])

    return full_response,calls_list


# Chat Loops Start from Here  
while True:
    user_input=input("\n You:")

    if user_input.lower() in ["exit","quit","bye","goodbye"]:
        break

    messages.append({
        "role":"user",
        "content":user_input,
    })

# Chain Looping Start from Here 

    # while True: - To prevent from infinite tool calling we are moving to for loop
    for loop in range(maxStep):
        full_response, tool_calls = stream_chat(messages)

        debugTool(f"Step {loop + 1}: model requested {len(tool_calls)} tool call(s)")

        if not tool_calls:
            messages.append({"role": "assistant", "content": full_response})
            break

        messages.append({
            "role": "assistant",
            "content": full_response or None,
            "tool_calls": build_tool_calls_payload(tool_calls),
        })

        for tool_call in tool_calls:
            result = runTool(tool_call)
            debugTool(f"    {result}")
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result),
            })


