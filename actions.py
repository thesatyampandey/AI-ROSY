import subprocess
from pathlib import Path
import platform
import os
import sys
import yaml
from datetime import datetime

from rich.console import Console
from rich.text import Text

console = Console()

class Actions:
    def __init__(self, config: dict, memory_manager=None):
        self.config = config
        self.memory_manager = memory_manager

    def _print_error(self, message: str):
        console.print(Text(f"Error: {message}", style="bold red"))

    def _print_info(self, message: str):
        console.print(Text(f"Info: {message}", style="blue"))

    def open_application(self, app_name: str):
        """Opens a specified application using xdg-open."""
        self._print_info(f"Attempting to open application: {app_name}")
        try:
            # Ensure app_name is clean to prevent shell injection (though xdg-open mitigates some)
            clean_app_name = app_name.strip()
            subprocess.run(["xdg-open", clean_app_name], check=True)
            self._print_info(f"Successfully opened {clean_app_name}.")
        except FileNotFoundError:
            self._print_error(f"xdg-open not found. Is it installed?")
        except subprocess.CalledProcessError as e:
            self._print_error(f"Failed to open {clean_app_name}: {e}")
        except Exception as e:
            self._print_error(f"An unexpected error occurred: {e}")

    def open_website(self, url: str):
        """Opens a specified URL in the default web browser using xdg-open."""
        self._print_info(f"Attempting to open website: {url}")
        try:
            # Add http:// if not present for xdg-open to work reliably with domain names
            if not url.startswith(("http://", "https://")):
                url = "http://" + url
            subprocess.run(["xdg-open", url], check=True)
            self._print_info(f"Successfully opened {url}.")
        except FileNotFoundError:
            self._print_error(f"xdg-open not found. Is it installed?")
        except subprocess.CalledProcessError as e:
            self._print_error(f"Failed to open {url}: {e}")
        except Exception as e:
            self._print_error(f"An unexpected error occurred: {e}")

    def web_search(self, query: str):
        """Performs a web search using Google in the default browser."""
        self._print_info(f"Performing web search for: {query}")
        search_url = f"https://www.google.com/search?q={query}"
        self.open_website(search_url)

    def list_files(self, path: str = "."):
        """Lists files and directories in the given path."""
        target_path = Path(path).expanduser()
        self._print_info(f"Listing files in: {target_path}")
        if not target_path.exists():
            self._print_error(f"Path not found: {target_path}")
            return
        if not target_path.is_dir():
            self._print_error(f"Path is not a directory: {target_path}")
            return

        try:
            files_and_dirs = []
            for item in target_path.iterdir():
                status = "[DIR]" if item.is_dir() else "[FILE]"
                files_and_dirs.append(f"{status} {item.name}")
                console.print(Text(files_and_dirs[-1], style="green"))
        except Exception as e:
            self._print_error(f"Failed to list files in {target_path}: {e}")

    def read_file_contents(self, file_path: str):
        """Reads the contents of a specified file aloud (output to console for now)."""
        target_file = Path(file_path).expanduser()
        self._print_info(f"Attempting to read file: {target_file}")
        if not target_file.exists():
            self._print_error(f"File not found: {target_file}")
            return
        if not target_file.is_file():
            self._print_error(f"Path is not a file: {target_file}")
            return

        try:
            with open(target_file, 'r') as f:
                contents = f.read()
                console.print(Text(f"Contents of {target_file}:\n{contents}", style="magenta"))
                # TODO: Integrate TTS here to read aloud
        except Exception as e:
            self._print_error(f"Failed to read file {target_file}: {e}")

    def get_system_info(self):
        """Displays system information (Ubuntu version, Python version, machine architecture)."""
        self._print_info("Gathering system information...")

        info_lines = []

        try:
            os_name = platform.system()
            if os_name == "Linux":
                lsb_release_info = subprocess.run(["lsb_release", "-d"], capture_output=True, text=True, check=True).stdout.strip()
                line = f"Operating System: {lsb_release_info.split('\t')[1] if '\t' in lsb_release_info else lsb_release_info}"
                console.print(Text(line, style="yellow"))
                info_lines.append(line)
            else:
                line = f"Operating System: {os_name} {platform.release()}"
                console.print(Text(line, style="yellow"))
                info_lines.append(line)
        except Exception:
            line = f"Operating System: {platform.platform()}"
            console.print(Text(line, style="yellow"))
            info_lines.append(line)

        line = f"Python Version: {sys.version.split('\n')[0]}"
        console.print(Text(line, style="yellow"))
        info_lines.append(line)

        line = f"Machine Architecture: {platform.machine()}"
        console.print(Text(line, style="yellow"))
        info_lines.append(line)

    def take_screenshot(self):
        """Takes a screenshot and saves it to a file."""
        screenshots_dir = Path.cwd() / "screenshots"
        screenshots_dir.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.png"
        filepath = screenshots_dir / filename

        self._print_info(f"Attempting to take screenshot and save to: {filepath}")
        try:
            # Using gnome-screenshot for Ubuntu
            subprocess.run(["gnome-screenshot", "-f", str(filepath)], check=True)
            self._print_info(f"Screenshot saved to {filepath}")
        except FileNotFoundError:
            self._print_error("gnome-screenshot not found. Please install it (e.g., sudo apt install gnome-screenshot).")
        except subprocess.CalledProcessError as e:
            self._print_error(f"Failed to take screenshot: {e}")
        except Exception as e:
            self._print_error(f"An unexpected error occurred during screenshot: {e}")

    def _toggle_network_device(self, device_type: str, state: str):
        """Helper to turn on/off network devices using nmcli."""
        self._print_info(f"Attempting to turn {state} {device_type}.")
        try:
            # nmcli requires sudo for some operations, or appropriate user permissions
            # For simplicity, we'll try without sudo first, but note the potential need
            subprocess.run(["nmcli", device_type, state], check=True)
            self._print_info(f"Successfully turned {state} {device_type}.")
        except FileNotFoundError:
            self._print_error(f"nmcli not found. Is NetworkManager installed and running?")
        except subprocess.CalledProcessError as e:
            self._print_error(f"Failed to turn {state} {device_type}. This might require sudo privileges or appropriate user permissions. Error: {e}")
        except Exception as e:
            self._print_error(f"An unexpected error occurred: {e}")

    def turn_on_wifi(self):
        """Turns on Wi-Fi."""
        self._toggle_network_device("radio", "wifi on")

    def turn_on_bluetooth(self):
        """Turns on Bluetooth."""
        # Using systemctl for bluetooth as nmcli doesn't directly manage it
        # bluetoothctl might also be an option for more granular control, but systemctl is simpler for on/off
        self._print_info("Attempting to turn on Bluetooth.")
        try:
            subprocess.run(["sudo", "systemctl", "start", "bluetooth"], check=True)
            self._print_info("Successfully turned on Bluetooth.")
        except FileNotFoundError:
            self._print_error("systemctl or bluetooth service not found. Is Bluetooth installed?")
        except subprocess.CalledProcessError as e:
            self._print_error(f"Failed to turn on Bluetooth. This might require sudo privileges. Error: {e}")
        except Exception as e:
            self._print_error(f"An unexpected error occurred during Bluetooth activation: {e}")


    def shutdown_system(self):
        """Initiates system shutdown (disabled by default, requires confirmation)."""
        if not self.config["dangerous_actions"].get("shutdown", False):
            self._print_info("System shutdown is disabled in config.yaml.")
            return

        confirm = self.config.get("confirm_destructive_actions", True)

        if confirm:
            response = console.input(Text("Are you sure you want to shut down the system? (yes/no): ", style="bold red"))
            if response.lower() != 'yes':
                self._print_info("Shutdown cancelled.")
                return
        
        self._print_info("Attempting to shut down the system.")
        try:
            # The command for shutdown on Linux. 'sudo' might be required.
            # We'll use a safer command for now that typically requires user interaction or sudo privileges
            # For a real shutdown, 'sudo shutdown -h now' is common, but requires password
            subprocess.run(["systemctl", "poweroff"], check=True)
            # If systemctl poweroff doesn't work directly, try 'sudo shutdown -h now'
            # print(Text("System will shut down now.", style="bold red"))
        except subprocess.CalledProcessError as e:
            self._print_error(f"Failed to shut down system. This often requires root privileges or passwordless sudo setup: {e}")
        except Exception as e:
            self._print_error(f"An unexpected error occurred during shutdown: {e}")
