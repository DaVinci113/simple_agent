import subprocess
import platform

from ddgs import DDGS


LLM_TOOLS = [
    {"type": "function",
     "function": {
         "name": "bash",
         "description": "Execute a shell command and return the output.",
         "parameters": {"type": "object",
                        "properties": {"command": {"type": "string",
                                                   "description": "The bash command to execute."}},
                        "required": ["command"]}}},

    {"type": "function", "function": {
        "name": "web_search",
        "description": "Search the web. Use for docs, library versions, recent events, anything you are unsure about.",
        "parameters": {"type": "object",
                       "properties": {"query": {"type": "string", "description": "Search query"}},
                       "required": ["query"],
         }}},
    {"type": "function", "function": {
        "name": "system_os",
        "description": "Return the operating system name.",
        "parameters": {"type": "object", "properties": {}}
         }},
]

def check_user_approve():
    user_approve = input("\nWould you like to approve this tool? (y/n): ")
    return user_approve.lower() == "y"

def check_system_os():
    system_os = platform.system()
    return system_os.lower()

def run_bash(command: str) -> str:
    try:
        command_result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=120)
        out = command_result.stdout + (f"\nSTDERR:\n{command_result.stderr}" if command_result.stderr else "")
        return f"Exit code: {command_result.returncode}\n{out}"
    except subprocess.TimeoutExpired:
        return "Error: command timed out after 120s"

def run_web_search(query):
    hits = DDGS(timeout=10).text(query, max_results=5)
    return "\n\n".join(f"{h['title']}\n{h['href']}\n{h['body']}" for h in hits) or "No results"


CALL_TOOLS = {
    "bash": run_bash,
    "web_search": run_web_search,
    "system_os": check_system_os,
}

def call_tool(name: str, arguments: dict) -> str|None:
    func = CALL_TOOLS.get(name)
    if not func:
        return f"Error: unknown tool '{name}'"
    if check_user_approve():
        try:
            return func(**arguments)
        except Exception as e:
            return f"Error calling {name}: {e}"
    else:
        return "Пользователь запретил использовать этот TOOL"