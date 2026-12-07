
import speech_recognition as sr
import asyncio
import edge_tts
import pygame
import os

VOICE = "en-US-GuyNeural"

# Initialize speech recognition
recognizer = sr.Recognizer()

# Initialize audio playback
pygame.mixer.init()


# JARVIS speaks
async def speak_async(text):
    filename = "jarvis_voice.mp3"

    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(filename)

    pygame.mixer.music.load(filename)
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        await asyncio.sleep(0.1)

    pygame.mixer.music.unload()

    if os.path.exists(filename):
        os.remove(filename)


def speak(text):
    print("JARVIS:", text)
    asyncio.run(speak_async(text))


# Listen to the user
def listen():
    with sr.Microphone() as source:
        print("\nListening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source)

    try:
        command = recognizer.recognize_google(audio)
        print("YOU:", command)
        return command.lower()

    except:
        print("Could not understand.")
        return ""


# Main JARVIS program
def start_jarvis():

    speak("Hello! I am Jarvis. How can I help you, mam?")

    while True:

        command = listen()

        if "hello" in command:
            speak("Hello! How can I help you today, mam?")

        elif "how are you" in command:
            speak("I am functioning perfectly. Thank you for asking.")

        elif "your name" in command:
            speak("I am Jarvis, your personal AI assistant.")

        elif command.strip() in [
            "stop", "stop jarvis", "exit", "quit",
            "goodbye", "goodbye jarvis",
            "shutdown", "shutdown jarvis"
        ]:
            speak("Shutting down. Have a great day, mam!")
            break

        elif command:
            speak("I am still learning that command.")


if __name__ == "__main__":
    start_jarvis()
