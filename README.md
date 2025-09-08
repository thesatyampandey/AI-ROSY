# Rosy AI Assistant

Rosy is a modular, safe, and extensible AI assistant designed to run locally on Ubuntu Linux. It can be controlled via voice or text commands.

## Features

-   **Text Mode**: Interact with Rosy by typing commands in the terminal.
-   **Voice Mode**: Use microphone input with Vosk (offline) or Google SpeechRecognition (online fallback).
-   **Voice Output**: Rosy responds with text in the terminal and speaks via pyttsx3.
-   **Core Abilities**:
    -   Open applications (`xdg-open`).
    -   Open websites in the default browser.
    -   Perform web searches via Google.
    -   List files in a specified folder.
    -   Read the contents of a file aloud.
    -   Display system information (Ubuntu version, Python version, machine architecture).
    -   **Take Screenshot**: Capture the current screen.
    -   **Turn on Wi-Fi**: Activates the wireless network adapter.
    -   **Turn on Bluetooth**: Activates the Bluetooth adapter.
    -   **Save Memories**: Rosy can remember custom text snippets.
    -   **Show Memories**: Display previously saved memories.
    -   **Show Tasks**: Display a log of recently performed actions.
    -   Quit on "quit" or "exit" commands.

## Installation (Ubuntu Linux)

1.  **Clone the repository (if applicable):**
    ```bash
    git clone <repository-url>
    cd rosy
    ```

2.  **Install Python 3.10+ and `venv`:**
    If you don't have Python 3.10 or newer, you can install it:
    ```bash
    sudo apt update
    sudo apt install python3.10 python3.10-venv
    ```

3.  **Create and activate a virtual environment:**
    ```bash
    python3.10 -m venv venv
    source venv/bin/activate
    ```

4.  **Install system dependencies for audio (for voice mode):**
    ```bash
    sudo apt install portaudio19-dev python3-pyaudio
    ```

5.  **Install Python dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

6.  **Set up Gemini API Key:**
    Obtain a Gemini API key from [Google AI Studio](https://aistudio.google.com/)
    and set it as an environment variable:
    ```bash
    export GEMINI_API_KEY="AIzaSyAeUB9uBqIw9lbJqL5mLjKLZzeNQ1QMOfc"
    ```
    You can add this line to your `~/.bashrc` or `~/.profile` file to make it persistent.

## Configuration

Edit `config.yaml` to customize Rosy's behavior, including:

-   `assistant_name`: The name Rosy responds to.
-   `wake_word`: The phrase to activate voice mode.
-   `confirm_destructive_actions`: Toggle safety confirmations.
-   `app_allowlist`/`app_denylist`: Control which applications Rosy can open.
-   `website_allowlist`/`website_denylist`: Control which websites Rosy can open.
-   `dangerous_actions`: Enable/disable system shutdown/restart.

## Usage

To run Rosy in text mode:

```bash
python main.py --mode text
```

To run Rosy in voice mode:

```bash
python main.py --mode voice
```

## Project Structure

-   `main.py`: Entrypoint with Typer CLI.
-   `nlu.py`: Natural Language Understanding (NLU) using Gemini API.
-   `actions.py`: Core system actions (opening apps, websites, etc.).
-   `voice.py`: Handles microphone input and speech recognition.
-   `tts.py`: Text-to-Speech (TTS) using pyttsx3.
-   `memory.py`: Manages saving and retrieving memories and logging tasks using an SQLite database.
-   `config.yaml`: User configuration file.
-   `requirements.txt`: Python dependencies.
-   `README.md`: Project documentation.
