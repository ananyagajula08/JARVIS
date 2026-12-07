import pyautogui
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from ctypes import cast, POINTER
import subprocess

def get_volume_controller():
    devices = AudioUtilities.GetSpeakers()

    interface = devices.EndpointVolume

    return interface


def set_volume(level):
    try:
        volume = get_volume_controller()

        level = max(0, min(100, level))

        volume.SetMasterVolumeLevelScalar(level / 100, None)

        return f"Volume set to {level} percent."

    except Exception as error:
        print("Volume Error:", error)
        return "Sorry, I couldn't change the volume."


def increase_volume():
    try:
        volume = get_volume_controller()

        current = volume.GetMasterVolumeLevelScalar() * 100
        new_level = min(100, current + 10)

        volume.SetMasterVolumeLevelScalar(new_level / 100, None)

        return f"Volume increased to {round(new_level)} percent."

    except Exception as error:
        print("Volume Error:", error)
        return "Sorry, I couldn't increase the volume."


def decrease_volume():
    try:
        volume = get_volume_controller()

        current = volume.GetMasterVolumeLevelScalar() * 100
        new_level = max(0, current - 10)

        volume.SetMasterVolumeLevelScalar(new_level / 100, None)

        return f"Volume decreased to {round(new_level)} percent."

    except Exception as error:
        print("Volume Error:", error)
        return "Sorry, I couldn't decrease the volume."


def mute_volume():
    try:
        volume = get_volume_controller()
        volume.SetMute(1, None)

        return "Volume muted. Enjoy the silence!"

    except Exception as error:
        print("Volume Error:", error)
        return "Sorry, I couldn't mute the volume."


def unmute_volume():
    try:
        volume = get_volume_controller()
        volume.SetMute(0, None)

        return "Volume restored. Let there be sound!"

    except Exception as error:
        print("Volume Error:", error)
        return "Sorry, I couldn't unmute the volume."
    
def take_screenshot():
    try:
        from pathlib import Path

        pictures_folder = Path.home() / "Pictures"
        pictures_folder.mkdir(parents=True, exist_ok=True)

        screenshot = pyautogui.screenshot()

        filename = "JARVIS_Screenshot.png"
        screenshot_path = pictures_folder / filename

        screenshot.save(screenshot_path)

        return f"Screenshot saved successfully in your Pictures folder."

    except Exception as error:
        print("Screenshot Error:", error)
        return "Sorry, I couldn't save the screenshot."

def lock_computer():
    try:
        import ctypes

        ctypes.windll.user32.LockWorkStation()

        return "Locking your computer. See you soon!"

    except Exception as error:
        print("Lock Error:", error)
        return "Sorry, I couldn't lock your computer."

def turn_wifi_off():
    try:
        subprocess.run(
            ["netsh", "interface", "set", "interface", "Wi-Fi", "admin=disabled"],
            check=True
        )
        return "Wi-Fi turned off."

    except Exception as error:
        print("Wi-Fi Error:", error)
        return "Sorry, I couldn't turn off Wi-Fi. Administrator permission may be required."


def turn_wifi_on():
    try:
        subprocess.run(
            ["netsh", "interface", "set", "interface", "Wi-Fi", "admin=enabled"],
            check=True
        )
        return "Wi-Fi turned on."

    except Exception as error:
        print("Wi-Fi Error:", error)
        return "Sorry, I couldn't turn on Wi-Fi. Administrator permission may be required."

def get_wifi_status():
    try:
        result = subprocess.run(
            ["netsh", "interface", "show", "interface"],
            capture_output=True,
            text=True,
            check=True
        )

        for line in result.stdout.splitlines():
            if line.strip().endswith("Wi-Fi"):
                details = line.split()

                admin_state = details[0]
                connection_state = details[1]

                if admin_state == "Disabled":
                    return "Your Wi-Fi is currently turned off."

                if connection_state == "Connected":
                    return "Your Wi-Fi is on and connected to the internet."

                return "Your Wi-Fi is on, but it isn't connected to a network."

        return "I couldn't find your Wi-Fi adapter."

    except Exception as error:
        print("Wi-Fi Status Error:", error)
        return "Sorry, I couldn't check your Wi-Fi status."