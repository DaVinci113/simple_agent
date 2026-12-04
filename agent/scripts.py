import asyncio
import json

from agent.llm import main_llm_request, SYSTEM_PROMPT
from agent.tools import call_tool



async def agent_loop(user_message: str, max_steps: int):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]

    for turn in range(1, max_steps+1):
        print(f"\n{'=' * 60}\n🔄 Turn {turn}\n{'=' * 60}")
        content, tool_calls = await main_llm_request(messages)
        if content:
            print(f"\n🤖 {content}")
        if not tool_calls:
            print("(no text output)" if not content else "")
            print("✅ Agent finished")
            return
        prefix = "\n" if content else ""
        for tool_call in tool_calls:
            function = tool_call["function"]["name"]
            arguments = json.loads(tool_call["function"]["arguments"])
            tool_call_id = tool_call["id"]
            print(f"{prefix}🔧 Tool: {function}({json.dumps(arguments, ensure_ascii=False)})")
            result = call_tool(function, arguments)
            print(f"   → {result[:500]}{'...' if len(result) > 500 else ''}")
            messages.append({"role": "assistant", "content": content or None, "tool_calls": [tool_call]})
            messages.append({"role": "tool", "tool_call_id": tool_call_id, "content": result})
    print(f"\n⚠️  Max turns ({max_steps}) reached. Stopping.")

if "__main__" == __name__:
    user_prompt = input("Insert your prompt: ")
    max_steps = int(input("Insert your max steps: "))
    asyncio.run(agent_loop(user_prompt, max_steps))