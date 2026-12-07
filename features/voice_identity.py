import json
import os
import numpy as np
import parselmouth
import speech_recognition as sr

PROFILE_FILE = os.path.join(
    os.path.dirname(__file__),
    "voice_profile.json"
)


def get_saved_title():
    """Retrieve the previously saved form of address."""

    if os.path.exists(PROFILE_FILE):
        try:
            with open(PROFILE_FILE, "r") as file:
                profile = json.load(file)

            return profile.get("title")

        except (json.JSONDecodeError, OSError):
            return None

    return None


def save_title(title):
    """Save the selected form of address."""

    with open(PROFILE_FILE, "w") as file:
        json.dump({"title": title}, file, indent=4)

    return title


def reset_title():
    """Remove the saved voice profile."""

    if os.path.exists(PROFILE_FILE):
        os.remove(PROFILE_FILE)

    return "Voice profile reset."


def detect_voice_title():
    """Estimate voice type using average fundamental frequency (F0)."""

    recognizer = sr.Recognizer()

    print("\nJARVIS: Please speak a short sentence for voice calibration.")

    try:
        with sr.Microphone() as source:

            recognizer.adjust_for_ambient_noise(
                source,
                duration=1
            )

            print("Listening for voice calibration...")

            audio_data = recognizer.listen(
                source,
                timeout=10,
                phrase_time_limit=6
            )

        audio_bytes = audio_data.get_raw_data(
            convert_rate=16000,
            convert_width=2
        )

        audio_array = np.frombuffer(
            audio_bytes,
            dtype=np.int16
        ).astype(np.float64)

        sound = parselmouth.Sound(
            audio_array,
            sampling_frequency=16000
        )

        pitch = sound.to_pitch(
            time_step=0.01,
            pitch_floor=60,
            pitch_ceiling=500
        )

        frequencies = pitch.selected_array["frequency"]

        valid_frequencies = frequencies[frequencies > 0]

        if len(valid_frequencies) < 5:
            print("JARVIS: I couldn't analyse your voice clearly.")
            return None

        average_pitch = np.median(valid_frequencies)

        print(f"Detected average voice pitch: {average_pitch:.1f} Hz")

        if average_pitch < 165:
            title = "Sir"
        else:
            title = "Ma'am"

        save_title(title)

        print(f"JARVIS: Voice profile saved. I'll address you as {title}.")

        return title

    except (sr.WaitTimeoutError, sr.UnknownValueError):
        print("JARVIS: I couldn't hear you clearly.")
        return None

    except Exception as error:
        print("Voice detection error:", error)
        return None
