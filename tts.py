import pyttsx3
from rich.console import Console
from rich.text import Text

console = Console()

class TTS:
    def __init__(self):
        self.engine = None
        try:
            self.engine = pyttsx3.init()
            # Optional: Set properties like voice, rate, volume
            # voices = self.engine.getProperty('voices')
            # self.engine.setProperty('voice', voices[0].id) # Example: set to a female voice
            # self.engine.setProperty('rate', 150) # Speed of speech
        except Exception as e:
            console.print(Text(f"Error initializing pyttsx3: {e}", style="bold red"))
            self.engine = None

    def speak(self, text: str):
        """Converts text to speech."""
        if self.engine:
            try:
                self.engine.say(text)
                self.engine.runAndWait() # Process and speak the text, blocks until finished
            except Exception as e:
                console.print(Text(f"Error during TTS speak: {e}", style="bold red"))
        else:
            console.print(Text(f"TTS engine not initialized. Cannot speak: {text}", style="yellow"))

    def stop(self):
        """Stops any ongoing speech."""
        if self.engine:
            self.engine.stop()

    def __del__(self):
        """Ensures the TTS engine is stopped when the object is destroyed."""
        self.stop()


