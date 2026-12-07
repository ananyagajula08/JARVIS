
import asyncio
import edge_tts
import pygame
import os

VOICE = "en-US-GuyNeural"

async def speak(text):

    filename = "jarvis_voice.mp3"

    communicate = edge_tts.Communicate(
        text,
        VOICE
    )

    await communicate.save(filename)

    pygame.mixer.music.load(filename)
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        await asyncio.sleep(0.1)

    pygame.mixer.music.unload()

    if os.path.exists(filename):
        os.remove(filename)


async def main():

    pygame.mixer.init()

    await speak("Hello! I am Jarvis.")
    await speak("I am functioning perfectly.")
    await speak("All systems are online.")

    print("Voice test completed.")

    pygame.mixer.quit()


if __name__ == "__main__":
    asyncio.run(main())
