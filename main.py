
import speech_recognition as sr
import pyttsx3
import requests
import json
from datetime import datetime

# JARVIS AI CONFIGURATION
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"

# Voice engine
engine = pyttsx3.init()
engine.setProperty("rate", 175)

def speak(text):
    print("JARVIS:", text)
    engine.say(text)
    engine.runAndWait()

def listen():
    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        print("\nListening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)

        try:
            audio = recognizer.listen(
                source, timeout=5, phrase_time_limit=10
            )
            query = recognizer.recognize_google(audio)
            print("YOU:", query)
            return query.lower()

        except sr.WaitTimeoutError:
            return ""

        except sr.UnknownValueError:
            speak("Sorry, I could not understand.")
            return ""

        except sr.RequestError:
            speak("Speech recognition service is unavailable.")
            return ""

def ask_ollama(prompt):
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are Jarvis, a helpful AI assistant. "
                            "Reply naturally in Hinglish when appropriate."
                        )
                    },
                    {"role": "user", "content": prompt}
                ],
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()
        return response.json()["message"]["content"]

    except requests.exceptions.RequestException:
        return "Ollama se connection nahi ho raha. Please check Ollama."

def main():
    speak("Hello! Jarvis is now online.")

    while True:
        query = listen()

        if not query:
            continue

        if any(word in query for word in ["exit", "quit", "stop"]):
            speak("Goodbye! Shutting down.")
            break

        if "time" in query:
            current_time = datetime.now().strftime("%I:%M %p")
            speak("The time is " + current_time)
            continue

        answer = ask_ollama(query)
        speak(answer)

if __name__ == "__main__":
    main()
