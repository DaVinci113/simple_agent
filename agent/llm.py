import asyncio
import os
from asyncio import timeout

import aiohttp

from dotenv import load_dotenv

from agent.tools import LLM_TOOLS

load_dotenv(verbose=True)

api_key = os.getenv("API_KEY")
llm_url = os.getenv("LLM_URL")
llm_model = os.getenv("LLM_MODEL")

SYSTEM_PROMPT = """\
You are a coding agent. Your job is to help the user with programming tasks.
You have access to tools: `bash` — which executes shell commands and returns stdout/stderr.
Workflow:
1. Plan what needs to be done.
2. Use `bash` to read files, run commands, write code, etc.
3. After gathering enough information or completing the task, give your final answer in natural language.
4. To finish, reply with a regular message (no tool call).

Be concise. Explain what you're doing before each command."""

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}",
}

def check_user_prompt(user_prompt)-> bool:
    """Проверка промпта пользователя"""
    return True

def create_payload(message) -> dict:
    """Создание json с user_prompt, system_prompt"""
    payload = {
        "model": llm_model,
        "messages": message,
        "tools": LLM_TOOLS,
        "tools_choice": "auto",
    }
    return payload

async def llm_request(message: dict | list[dict]) -> dict:
    """Соединение и запрос в локальную ЛЛМ"""
    payload = create_payload(message)
    async with aiohttp.ClientSession() as session:
        async with session.post(url=llm_url, headers=headers, json=payload, timeout=300) as resp:
            try:
                status: int = resp.status
                if status != 200:
                    return {"content": f"LLM Error: HTTP {resp.status} ", "tools_call": []}
                response = await resp.json()
                return response["choices"][0]["message"]
            except Exception as e:
                return {"content": f"LLM Error: HTTP {e} ", "tools_call": []}

async def main_llm_request(message):
    response = await llm_request(message)
    tool_calls = response.get("tool_calls") or []
    content = response.get("content")
    return content, tool_calls

if __name__ == "__main__":
    prompt = input("Insert your prompt: ")
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ]
    resp = asyncio.run(llm_request(messages))

    print(resp)