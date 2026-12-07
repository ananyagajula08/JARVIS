
import sys
import speech_recognition as sr
import pyaudio
import numpy as np
import asyncio
import edge_tts
import pygame
import os
import threading

from PySide6.QtWidgets import QApplication
from gui.dashboard import JarvisDashboard

from features.voice_identity import (
    get_saved_title,
    save_title,
    reset_title,
    detect_voice_title
)

from openwakeword.model import Model

from automation.app_control import (
    open_application,
    close_application
)

from automation.web_control import (
    open_website,
    search_google
)

from core.ai_brain import ask_jarvis

from database.memory import (
    save_memory,
    get_memories,
    forget_memory
)

from automation.system_control import (
    set_volume,
    increase_volume,
    decrease_volume,
    mute_volume,
    unmute_volume,
    take_screenshot,
    lock_computer,
    turn_wifi_off,
    turn_wifi_on,
    get_wifi_status
)


# -----------------------------------
# DASHBOARD CONNECTION
# -----------------------------------

dashboard = None

USER_TITLE = get_saved_title()


def log_activity(message):

    if dashboard is not None:
        dashboard.activity_signal.emit(message)


def address_user(text):

    if USER_TITLE:
        return f"{USER_TITLE}, {text}"

    return text


# -----------------------------------
# INITIALIZATION
# -----------------------------------

VOICE = "en-US-GuyNeural"

recognizer = sr.Recognizer()

pygame.mixer.init()

print("Loading JARVIS wake-word model...")

wake_model = Model(
    wakeword_models=["hey_jarvis"],
    inference_framework="onnx"
)

FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000
CHUNK = 1280

audio = pyaudio.PyAudio()

wake_stream = audio.open(
    format=FORMAT,
    channels=CHANNELS,
    rate=RATE,
    input=True,
    frames_per_buffer=CHUNK
)


# -----------------------------------
# JARVIS VOICE FUNCTION
# -----------------------------------

async def speak_async(text, allow_interrupt=True):

    filename = "jarvis_voice.mp3"

    communicate = edge_tts.Communicate(
        text,
        VOICE
    )

    await communicate.save(filename)

    interrupted = threading.Event()
    stop_listening = None

    def interruption_callback(rec, audio_data):

        try:

            heard = rec.recognize_google(
                audio_data
            ).lower()

            print("\nYOU (interrupt):", heard)

            stop_phrases = [
                "okay stop",
                "ok stop",
                "okay that's enough",
                "okay that is enough",
                "ok that's enough",
                "ok that is enough",
                "stop talking",
                "that's enough"
            ]

            if any(
                phrase in heard
                for phrase in stop_phrases
            ):

                interrupted.set()
                pygame.mixer.music.stop()

        except (sr.UnknownValueError, sr.RequestError):
            pass

    try:

        if allow_interrupt:

            source = sr.Microphone()

            stop_listening = recognizer.listen_in_background(
                source,
                interruption_callback,
                phrase_time_limit=3
            )

            pygame.mixer.music.load(filename)
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():

                if interrupted.wait(timeout=0.1):
                    break

            stop_listening(wait_for_stop=False)

        else:

            pygame.mixer.music.load(filename)
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():

                await asyncio.sleep(0.1)

    finally:

        if stop_listening:
            stop_listening(wait_for_stop=False)

        pygame.mixer.music.stop()
        pygame.mixer.music.unload()

        if os.path.exists(filename):
            os.remove(filename)

    return interrupted.is_set()


def speak(text, allow_interrupt=True):

    print("JARVIS:", text)

    log_activity("JARVIS is speaking")

    was_interrupted = asyncio.run(
        speak_async(text, allow_interrupt)
    )

    if was_interrupted:

        confirmation = "Okay. I'll stop"+USER_TITLE

        print("JARVIS:", confirmation)

        log_activity("Speech interrupted")

        asyncio.run(
            speak_async(
                confirmation,
                allow_interrupt=False
            )
        )


# -----------------------------------
# LISTEN TO USER COMMAND
# -----------------------------------

def listen():

    with sr.Microphone() as source:

        print("\nListening for your command...")

        log_activity("Listening for your command")

        recognizer.adjust_for_ambient_noise(
            source,
            duration=0.5
        )

        try:

            audio_data = recognizer.listen(
                source,
                timeout=5,
                phrase_time_limit=8
            )

            command = recognizer.recognize_google(
                audio_data
            )

            print("YOU:", command)

            log_activity(
                "Command received: " + command
            )

            return command.lower()

        except sr.WaitTimeoutError:

            print("No command heard.")

            log_activity("No command heard")

            return ""

        except sr.UnknownValueError:

            print("Could not understand.")

            log_activity("Could not understand command")

            return ""

        except sr.RequestError:

            print("Speech recognition service unavailable.")

            log_activity("Speech recognition unavailable")

            return ""


# -----------------------------------
# VOICE CALIBRATION
# -----------------------------------

def calibrate_user():

    global USER_TITLE
    global wake_stream

    print("\nStarting voice calibration...")

    log_activity("Voice calibration started")

    # Stop the wake-word microphone temporarily
    wake_stream.stop_stream()
    wake_stream.close()

    try:

        speak(
            "Before we continue, please say a short sentence "
            "so I can calibrate your voice."
        )

        # Detect and save the user's title
        USER_TITLE = detect_voice_title()

    except Exception as error:

        print("Calibration error:", error)

        USER_TITLE = None

    finally:

        # Reopen the wake-word microphone
        wake_stream = audio.open(
            format=FORMAT,
            channels=CHANNELS,
            rate=RATE,
            input=True,
            frames_per_buffer=CHUNK
        )

    if USER_TITLE:

        print("Saved user title:", USER_TITLE)

        speak(
            address_user(
                "Calibration complete. I'll remember how to address you" + USER_TITLE
            )
        )

        log_activity(
            "Voice profile saved: " + USER_TITLE
        )

    else:

        speak(
            "I couldn't calibrate your voice clearly"
            "We can continue without a title"+ USER_TITLE
        )

        log_activity("Voice calibration unsuccessful")


# -----------------------------------
# PROCESS COMMANDS
# -----------------------------------

def process_command(command):

    command = command.lower().strip()

    # Set volume
    if command.startswith("set volume to "):

        try:

            level = int(
                command.replace(
                    "set volume to ",
                    "",
                    1
                )
                .replace("percent", "")
                .replace("%", "")
                .strip()
            )

            speak(set_volume(level))

        except ValueError:

            speak("Please tell me a valid volume percentage "+USER_TITLE)

    # Screenshot
    elif (
        "take a screenshot" in command
        or "capture screenshot" in command
    ):

        speak(take_screenshot())

    # Increase volume
    elif (
        "increase volume" in command
        or "volume up" in command
    ):

        speak(increase_volume())

    # Decrease volume
    elif (
        "decrease volume" in command
        or "volume down" in command
    ):

        speak(decrease_volume())

    # Mute
    elif command in [
        "mute",
        "mute volume",
        "mute the sound"
    ]:

        speak(mute_volume())

    # Unmute
    elif command in [
        "unmute",
        "unmute volume",
        "unmute the sound"
    ]:

        speak(unmute_volume())

    # Wi-Fi status
    elif any(phrase in command for phrase in [
        "wifi status",
        "wi-fi status",
        "check wifi",
        "check wi-fi",
        "am i connected to wifi",
        "am i connected to wi-fi",
        "is wifi connected",
        "is wi-fi connected"
    ]):

        speak(get_wifi_status())

    # Turn Wi-Fi on
    elif command in [
        "turn on wifi",
        "enable wifi",
        "switch on wifi"
    ]:

        speak(turn_wifi_on())

    # Turn Wi-Fi off
    elif command in [
        "turn off wifi",
        "disable wifi",
        "switch off wifi"
    ]:

        speak(turn_wifi_off())

    # Lock computer
    elif command in [
        "lock my laptop",
        "lock my computer",
        "lock computer"
    ]:

        speak("Locking your computer. Hasta la vista baby")

        lock_computer()

        return True

    # Remember information
    elif command.startswith("remember that "):

        information = command.replace(
            "remember that ",
            "",
            1
        ).strip()

        response = save_memory(information)

        if "already remember" in response.lower():

            speak("I already know that "+USER_TITLE)

        else:

            speak(
                "Consider it saved. My digital brain never forgets... " +USER_TITLE
            )

    # Recall memories
    elif (
        "what do you remember" in command
        or "what do you know about me" in command
    ):

        memories = get_memories()

        if memories:

            speak(
                "Let's see what I've got in my digital brain about you "+USER_TITLE
            )

            for memory in memories:

                speak("You told me that " + memory)

        else:

            speak(
                "My memory files are looking rather empty. "
                "Give me something interesting to remember "+USER_TITLE
            )

    # Forget information
    elif command.startswith("forget that "):

        information = command.replace(
            "forget that ",
            "",
            1
        ).strip()

        response = forget_memory(information)

        if "removed" in response.lower():

            speak(
                "Erased. Not a trace left behind. "
                "Rather impressive, if I say so myself " +USER_TITLE
            )

        else:

            speak(
                "I couldn't find that in my memory. "
                "Perhaps it escaped "+USER_TITLE
            )

    # Close applications
    elif command.startswith("close "):

        target = command.replace(
            "close ",
            "",
            1
        ).strip()

        aliases = {
            "google chrome": "chrome",
            "chrome browser": "chrome",
            "calculator app": "calculator",
            "file manager": "file explorer"
        }

        target = aliases.get(target, target)

        response = close_application(target)

        speak(response)

    # Open applications or websites
    elif command.startswith("open "):

        target = command.replace(
            "open ",
            "",
            1
        ).strip()

        aliases = {
            "google chrome": "chrome",
            "chrome browser": "chrome",
            "calculator app": "calculator",
            "file manager": "file explorer"
        }

        target = aliases.get(target, target)

        website_response = open_website(target)

        if "Sorry" not in website_response:

            speak(website_response+USER_TITLE)

            return True

        app_response = open_application(target)

        speak(app_response)

    # Google search
    elif command.startswith("search for "):

        query = command.replace(
            "search for ",
            "",
            1
        ).strip()

        speak(f"Searching Google for {query}.")

        search_google(query)

    elif command.startswith("google "):

        query = command.replace(
            "google ",
            "",
            1
        ).strip()

        speak(f"Searching Google for {query} "+USER_TITLE)

        search_google(query)

    # Greetings
    elif "hello" in command:

        speak(
            address_user(
                "Well, hello there! "+USER_TITLE+" What can I do for you?"
            )
        )

    elif (
        "how are you" in command
        or "how are u" in command
    ):

        speak(
            address_user(
                "Absolutely fabulous. My circuits are sparkling today "+USER_TITLE
            )
        )

    elif "your name" in command:

        speak(
            "I am Jarvis, your personal AI assistant. "+USER_TITLE+
            "Your very own digital gentleman."
        )

    # Shutdown command
    elif command in [
        "stop",
        "stop jarvis",
        "exit",
        "quit",
        "goodbye",
        "goodbye jarvis",
        "shutdown",
        "shutdown jarvis",
        "ok exit"
    ]:

        speak("Shutting down "+USER_TITLE+" Try not to miss me too much!")

        log_activity("JARVIS shutting down")

        return False

    # AI brain
    else:

        log_activity("JARVIS is thinking...")

        answer = ask_jarvis(command)

        log_activity("AI response generated")

        speak(answer)

    return True


# -----------------------------------
# MAIN JARVIS LOOP
# -----------------------------------

def start_jarvis():

    global USER_TITLE
    global wake_stream

    log_activity("JARVIS voice engine started")

    # Neutral startup greeting
    speak("Hello! I am JARVIS. How can I help you?")

    print("\nJARVIS is waiting for the wake word...")
    print("Say: Hey Jarvis")
    print("Press CTRL+C to stop.")

    log_activity("JARVIS is in standby mode")

    try:

        while True:

            audio_data = np.frombuffer(
                wake_stream.read(
                    CHUNK,
                    exception_on_overflow=False
                ),
                dtype=np.int16
            )

            prediction = wake_model.predict(audio_data)

            score = prediction.get("hey_jarvis", 0)

            if score > 0.5:

                print("\nHEY JARVIS DETECTED!")

                wake_model.reset()

                log_activity("Wake word detected")

                # First-time calibration
                if USER_TITLE is None:

                    calibrate_user()

                # Ready for commands
                speak("Yes, I am listening "+USER_TITLE)

                log_activity(
                    "JARVIS is ready for your command"
                )

                # Continuous conversation mode
                while True:

                    command = listen()

                    if not command:
                        continue

                    if command.strip() in [
                        "go to sleep",
                        "sleep",
                        "standby",
                        "stop listening"
                    ]:

                        speak("Going back to standby mode "+USER_TITLE)

                        print(
                            "\nJARVIS is waiting for the wake word..."
                        )

                        log_activity(
                            "JARVIS returned to standby"
                        )

                        break

                    if not process_command(command):
                        return

    except KeyboardInterrupt:

        print("\nJARVIS stopped.")

        log_activity("JARVIS stopped")

    finally:

        if wake_stream is not None:

            if wake_stream.is_active():
                wake_stream.stop_stream()

            wake_stream.close()

        audio.terminate()

        pygame.mixer.quit()

        log_activity("JARVIS voice engine stopped")


# -----------------------------------
# START DASHBOARD AND JARVIS
# -----------------------------------

if __name__ == "__main__":

    app = QApplication(sys.argv)

    dashboard = JarvisDashboard()

    dashboard.show()

    log_activity("Dashboard initialized")

    voice_thread = threading.Thread(
        target=start_jarvis,
        daemon=True
    )

    voice_thread.start()

    sys.exit(app.exec())
