import pyaudio
import numpy as np
from openwakeword.model import Model

# Load the Hey Jarvis model
print("Loading JARVIS wake-word model...")

model = Model(
    wakeword_models=["hey_jarvis"],
    inference_framework="tflite"
)

# Microphone configuration
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000
CHUNK = 1280

audio = pyaudio.PyAudio()

stream = audio.open(
    format=FORMAT,
    channels=CHANNELS,
    rate=RATE,
    input=True,
    frames_per_buffer=CHUNK
)

print("\nJARVIS is waiting for you...")
print("Say: Hey Jarvis")
print("Press CTRL+C to stop.\n")

try:
    while True:

        audio_data = np.frombuffer(
            stream.read(CHUNK, exception_on_overflow=False),
            dtype=np.int16
        )

        prediction = model.predict(audio_data)

        score = prediction.get("hey_jarvis", 0)

        if score > 0.5:
            print("\nHEY JARVIS DETECTED!")
            print("Wake-word confidence:", round(float(score), 3))
            model.reset()

except KeyboardInterrupt:
    print("\nWake-word detection stopped.")

finally:
    stream.stop_stream()
    stream.close()
    audio.terminate()
