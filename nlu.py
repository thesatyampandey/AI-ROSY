import os
import json
import google.generativeai as genai
from rich.console import Console
from rich.text import Text

console = Console()

class NLU:
    def __init__(self):
        self.api_key = os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            console.print(Text("Error: GEMINI_API_KEY environment variable not set.", style="bold red"))
            raise ValueError("GEMINI_API_KEY not set")
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('models/gemini-1.5-flash') # Re-enable with a suitable model

        # Removed temporary debugging code for listing models
        
        # Original system prompt (ensure it's not duplicated)
        self.system_prompt = """You are Rosy's NLU parser. Extract intent and arguments from this user input. Return JSON with fields {intent: string, argument: string|null}. Define intents such as: OPEN_APP, OPEN_WEBSITE, WEB_SEARCH, LIST_FILES, READ_FILE, SYSTEM_INFO, SHUTDOWN, SAVE_MEMORY, SHOW_MEMORIES, SHOW_TASKS, TAKE_SCREENSHOT, TURN_ON_WIFI, TURN_ON_BLUETOOTH, UNKNOWN. For 'OPEN_APP', the argument is the application name (e.g., 'terminal', 'firefox'). For 'OPEN_WEBSITE', the argument is the URL (e.g., 'google.com', 'https://github.com'). For 'WEB_SEARCH', the argument is the search query. For 'LIST_FILES' and 'READ_FILE', the argument is the directory or file path. For 'SYSTEM_INFO', 'SHUTDOWN', 'SHOW_MEMORIES', 'SHOW_TASKS', 'TAKE_SCREENSHOT', 'TURN_ON_WIFI', 'TURN_ON_BLUETOOTH', 'UNKNOWN', the argument should be null. For 'SAVE_MEMORY', the argument is the content to be remembered. Always provide an argument if applicable. If you cannot determine a specific intent, use 'UNKNOWN'."""

    def parse_input(self, user_input: str) -> tuple[str, str | None]:
        """Sends user input to Gemini for intent and argument extraction."""
        try:
            response = self.model.generate_content(
                [self.system_prompt, f"User input: {user_input}"]
            )
            # Assuming Gemini returns content in parts and the first part is the JSON string
            json_output = response.text.strip()
            
            # Attempt to clean up common issues with JSON output from LLMs
            if json_output.startswith("```json") and json_output.endswith("```"):
                json_output = json_output[7:-3].strip()
            
            parsed_data = json.loads(json_output)
            intent = parsed_data.get("intent", "UNKNOWN").upper()
            argument = parsed_data.get("argument")
            return intent, argument
        except Exception as e:
            console.print(Text(f"Error parsing NLU with Gemini: {e}", style="bold red"))
            return "UNKNOWN", None
