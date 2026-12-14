"""A small voice assistant starter inspired by Jarvis.

SpeechRecognition's Google recognizer sends recorded speech to Google's service.
Do not say passwords or other private information. Text-to-speech runs locally.
"""

from datetime import datetime
from urllib.parse import quote_plus
import webbrowser

try:
    import speech_recognition as sr
    import pyttsx3
except ImportError as exc:
    missing = "SpeechRecognition[audio]" if "speech_recognition" in str(exc) else "pyttsx3"
    raise SystemExit(
        f"Missing package: {missing}\n"
        'Install dependencies with: py -m pip install "SpeechRecognition[audio]" pyttsx3'
    ) from exc

WAKE_WORD = "jarvis"
LANGUAGE = "en-US"
SITES = {
    "google": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "wikipedia": "https://www.wikipedia.org",
    "github": "https://github.com",
}

speaker = pyttsx3.init()
speaker.setProperty("rate", 175)
listener = sr.Recognizer()


def speak(message: str) -> None:
    print(f"Jarvis: {message}")
    speaker.say(message)
    speaker.runAndWait()


def listen(timeout: int = 6, phrase_time_limit: int = 7) -> str:
    """Listen once and return recognized words, or an empty string."""
    try:
        with sr.Microphone() as microphone:
            audio = listener.listen(
                microphone,
                timeout=timeout,
                phrase_time_limit=phrase_time_limit,
            )
        return listener.recognize_google(audio, language=LANGUAGE).lower().strip()
    except sr.WaitTimeoutError:
        return ""
    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that.")
        return ""
    except sr.RequestError:
        speak("Speech recognition is unavailable. Check your internet connection.")
        return ""
    except OSError:
        speak("I can't access a microphone. Check that one is connected and enabled.")
        raise


def handle_command(command: str) -> bool:
    """Run a supported command. Return False when the user asks to quit."""
    if not command:
        return True

    if command in {"quit", "exit", "goodbye", "stop"}:
        speak("Goodbye.")
        return False

    if "help" in command or "what can you do" in command:
        speak("I can tell the time or date, open Google, YouTube, Wikipedia, or GitHub, and search the web.")
        return True

    if "time" in command:
        speak(f"It is {datetime.now().strftime('%I:%M %p')}.")
        return True

    if "date" in command or "day is it" in command:
        speak(f"Today is {datetime.now().strftime('%A, %B %d, %Y')}.")
        return True

    if command.startswith("open "):
        site_name = command.removeprefix("open ").strip().rstrip(".")
        if site_name in SITES:
            webbrowser.open(SITES[site_name])
            speak(f"Opening {site_name}.")
        else:
            speak("I know Google, YouTube, Wikipedia, and GitHub. Try saying open Google.")
        return True

    if command.startswith("search for "):
        query = command.removeprefix("search for ").strip()
    elif command.startswith("search "):
        query = command.removeprefix("search ").strip()
    else:
        query = ""

    if query:
        webbrowser.open("https://www.google.com/search?q=" + quote_plus(query))
        speak(f"Searching the web for {query}.")
        return True

    speak("I don't know that command yet. Say help to hear what I can do.")
    return True


def main() -> None:
    speak("Jarvis is ready. Say Jarvis, then give a command. Say stop to exit.")
    try:
        while True:
            heard = listen(timeout=8, phrase_time_limit=4)
            if WAKE_WORD not in heard:
                continue

            speak("Yes?")
            command = listen(timeout=7, phrase_time_limit=8)
            if not handle_command(command):
                break
    except KeyboardInterrupt:
        speak("Shutting down.")
    except OSError:
        return


if __name__ == "__main__":
    main()
