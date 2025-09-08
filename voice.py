import speech_recognition as sr
from rich.console import Console
from rich.text import Text
import os

console = Console()

class VoiceInput:
    def __init__(self, config: dict):
        self.config = config
        self.recognizer = sr.Recognizer()
        # TODO: Initialize Vosk model if chosen

    def _print_error(self, message: str):
        console.print(Text(f"Error: {message}", style="bold red"))

    def _print_info(self, message: str):
        console.print(Text(f"Info: {message}", style="blue"))

    def listen_for_command(self) -> str | None:
        """Listens for voice commands using the microphone."""
        self._print_info("Listening for command...")
        with sr.Microphone() as source:
            self.recognizer.adjust_for_ambient_noise(source)
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                self._print_info("Processing audio...")
                # Try Vosk first if configured, then fallback to Google SpeechRecognition
                # TODO: Implement Vosk recognition
                # recognized_text = self.recognizer.recognize_vosk(audio)
                recognized_text = self.recognizer.recognize_google(audio)
                self._print_info(f"You said: {recognized_text}")
                return recognized_text
            except sr.WaitTimeoutError:
                self._print_info("No speech detected.")
                return None
            except sr.UnknownValueError:
                self._print_error("Could not understand audio.")
                return None
            except sr.RequestError as e:
                self._print_error(f"Could not request results from Google Speech Recognition service; {e}")
                return None
            except Exception as e:
                self._print_error(f"An unexpected error occurred during voice input: {e}")
                return None

    def listen_for_wake_word(self) -> bool:
        """Listens for the configured wake word."""
        wake_word = self.config.get("wake_word", "hey rosy").lower()
        self._print_info(f"Listening for wake word: '{wake_word}'")
        with sr.Microphone() as source:
            self.recognizer.adjust_for_ambient_noise(source)
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=3)
                # TODO: Implement Vosk for wake word detection for offline capability
                recognized_text = self.recognizer.recognize_google(audio).lower()
                if wake_word in recognized_text:
                    self._print_info(f"Wake word detected: {wake_word}")
                    return True
                else:
                    self._print_info(f"Heard: {recognized_text}")
                    return False
            except sr.WaitTimeoutError:
                return False
            except sr.UnknownValueError:
                return False
            except sr.RequestError as e:
                self._print_error(f"Could not request results from Google Speech Recognition service; {e}")
                return False
            except Exception as e:
                self._print_error(f"An unexpected error occurred during wake word detection: {e}")
                return False


