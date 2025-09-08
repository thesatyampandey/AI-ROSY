import typer
from rich.console import Console
from rich.text import Text
import yaml
from pathlib import Path
import os
from flask import Flask, render_template, request, jsonify # Added Flask imports

from nlu import NLU
from actions import Actions
from tts import TTS
from voice import VoiceInput
from memory import MemoryManager

console = Console()
app = typer.Typer()

CONFIG_FILE = Path(__file__).parent / "config.yaml"

def load_config():
    """Loads the configuration from config.yaml."""
    if not CONFIG_FILE.exists():
        console.print(Text("Error: config.yaml not found!", style="bold red"))
        typer.Exit(1)
    with open(CONFIG_FILE, 'r') as f:
        return yaml.safe_load(f)

@app.command()
def main(mode: str = typer.Option("text", "--mode", "-m", help="Run mode: 'text' or 'voice'")):
    """
    Rosy AI Assistant: Your local, voice-controlled AI companion.
    """
    config = load_config()
    assistant_name = config.get("assistant_name", "Rosy")
    wake_word = config.get("wake_word", "hey rosy")

    # Initialize core components
    nlu_parser = NLU()
    memory_manager = MemoryManager() # Initialize MemoryManager
    actions = Actions(config, memory_manager) # Pass MemoryManager to Actions
    tts_engine = TTS()
    voice_input = VoiceInput(config)

    app_flask = Flask(__name__, static_folder='rosy', template_folder='rosy') # Initialize Flask app

    @app_flask.route('/')
    def index():
        return render_template('rosy/index.html')

    @app_flask.route('/chat', methods=['POST'])
    def chat():
        user_message = request.json.get('message')
        if not user_message:
            return jsonify({'response': 'No message received.'}), 400

        intent, argument = nlu_parser.parse_input(user_message)
        response_text = handle_intent(intent, argument, actions, memory_manager)
        return jsonify({'response': response_text})

    console.print(Text(f"Initializing {assistant_name} in {mode} mode...", style="bold green"))
    console.print(Text("Type 'quit' or 'exit' to stop.", style="italic"))

    if mode == "text":
        text_mode(config, nlu_parser, actions, tts_engine, memory_manager)
    elif mode == "voice":
        voice_mode(config, nlu_parser, actions, tts_engine, voice_input, memory_manager)
    elif mode == "web": # Added web mode
        console.print(Text(f"Starting web server for {assistant_name}...", style="bold green"))
        app_flask.run(host='0.0.0.0', port=5000)
    else:
        console.print(Text("Invalid mode. Please choose 'text', 'voice' or 'web'.", style="bold red"))
        raise typer.Exit(1)

def text_mode(config: dict, nlu_parser: NLU, actions: Actions, tts_engine: TTS, memory_manager: MemoryManager):
    """Handles text input and output."""
    assistant_name = config.get("assistant_name", "Rosy")
    while True:
        try:
            command = console.input(f"[bold blue]{assistant_name}>[/bold blue] ").strip()
            if command.lower() in ["quit", "exit"]:
                console.print(Text("Goodbye!", style="bold green"))
                tts_engine.speak("Goodbye!")
                break
            
            intent, argument = nlu_parser.parse_input(command)
            console.print(Text(f"Intent: {intent}, Argument: {argument}", style="cyan"))

            response_text = handle_intent(intent, argument, actions, memory_manager) # Pass memory_manager
            console.print(Text(f"Rosy: {response_text}", style="green"))
            tts_engine.speak(response_text)

        except KeyboardInterrupt:
            console.print(Text("\nGoodbye!", style="bold green"))
            tts_engine.speak("Goodbye!")
            break

def voice_mode(config: dict, nlu_parser: NLU, actions: Actions, tts_engine: TTS, voice_input: VoiceInput, memory_manager: MemoryManager):
    """Handles voice input and output."""
    assistant_name = config.get("assistant_name", "Rosy")
    wake_word = config.get("wake_word", "hey rosy")
    console.print(Text(f"Voice mode active. Say '{wake_word}' to activate {assistant_name}.", style="yellow"))
    while True:
        try:
            if voice_input.listen_for_wake_word():
                tts_engine.speak("Yes?")
                command = voice_input.listen_for_command()
                if command:
                    if command.lower() in ["quit", "exit"]:
                        console.print(Text("Goodbye!", style="bold green"))
                        tts_engine.speak("Goodbye!")
                        break
                    
                    intent, argument = nlu_parser.parse_input(command)
                    console.print(Text(f"Intent: {intent}, Argument: {argument}", style="cyan"))

                    response_text = handle_intent(intent, argument, actions, memory_manager) # Pass memory_manager
                    console.print(Text(f"Rosy: {response_text}", style="green"))
                    tts_engine.speak(response_text)
                else:
                    tts_engine.speak("I didn't catch that. Can you repeat?")
        except KeyboardInterrupt:
            console.print(Text("\nGoodbye!", style="bold green"))
            tts_engine.speak("Goodbye!")
            break
        except Exception as e:
            console.print(Text(f"An error occurred in voice mode: {e}", style="bold red"))
            tts_engine.speak("I encountered an error.")

def handle_intent(intent: str, argument: str | None, actions: Actions, memory_manager: MemoryManager) -> str:
    """Maps intents to actions and returns a response string."""
    response = "I'm not sure how to handle that request."
    outcome = "Failed"

    if intent == "OPEN_APP":
        if argument: 
            actions.open_application(argument)
            response = f"Opening {argument}."
            outcome = "Success"
        else:
            response = "Please specify an application to open."
    elif intent == "OPEN_WEBSITE":
        if argument:
            actions.open_website(argument)
            response = f"Opening {argument}."
            outcome = "Success"
        else:
            response = "Please specify a website to open."
    elif intent == "WEB_SEARCH":
        if argument:
            actions.web_search(argument)
            response = f"Searching the web for {argument}."
            outcome = "Success"
        else:
            response = "Please specify what you want to search for."
    elif intent == "LIST_FILES":
        actions.list_files(argument if argument else ".")
        response = "Listing files as requested."
        outcome = "Success"
    elif intent == "READ_FILE":
        if argument:
            actions.read_file_contents(argument)
            response = f"Reading contents of {argument}."
            outcome = "Success"
        else:
            response = "Please specify a file to read."
    elif intent == "SYSTEM_INFO":
        actions.get_system_info()
        response = "Here is the system information."
        outcome = "Success"
    elif intent == "SHUTDOWN":
        actions.shutdown_system()
        response = "Attempting to shut down the system."
        outcome = "Attempted"
    elif intent == "TAKE_SCREENSHOT":
        actions.take_screenshot()
        response = "Screenshot taken."
        outcome = "Success"
    elif intent == "TURN_ON_WIFI":
        actions.turn_on_wifi()
        response = "Attempting to turn on Wi-Fi."
        outcome = "Attempted"
    elif intent == "TURN_ON_BLUETOOTH":
        actions.turn_on_bluetooth()
        response = "Attempting to turn on Bluetooth."
        outcome = "Attempted"
    elif intent == "SAVE_MEMORY":
        if argument:
            memory_manager.save_memory(argument)
            response = "Memory saved."
            outcome = "Success"
        else:
            response = "What would you like me to remember?"
    elif intent == "SHOW_MEMORIES":
        memories = memory_manager.get_memories()
        if memories:
            response = "Here are your recent memories:"
            for ts, content in memories:
                response += f"\n- {ts}: {content}"
        else:
            response = "You have no memories saved."
        outcome = "Success"
    elif intent == "SHOW_TASKS":
        tasks = memory_manager.get_tasks()
        if tasks:
            response = "Here are your recent tasks:"
            for ts, i, arg, out in tasks:
                response += f"\n- {ts}: {i} (Arg: {arg if arg else 'N/A'}) -> {out}"
        else:
            response = "You have no tasks logged."
        outcome = "Success"
    elif intent == "UNKNOWN":
        response = "I didn't understand that command. Can you please rephrase?"
    
    # Log the performed task
    if intent not in ["UNKNOWN", "SAVE_MEMORY", "SHOW_MEMORIES", "SHOW_TASKS"]:
        memory_manager.log_task(intent, argument, outcome)

    return response

if __name__ == "__main__":
    app()
