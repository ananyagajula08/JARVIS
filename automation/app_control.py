
import subprocess
import os


def open_application(app_name):
  
    app_name = app_name.lower().strip()

    applications = {

        "notepad": "notepad.exe",

        "calculator": "calc.exe",

        "command prompt": "cmd.exe",

        "file explorer": "explorer.exe",

        "paint": "mspaint.exe",

    }

    if app_name == "chrome":
        chrome_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.expandvars(
                r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"
            )
        ]

        for path in chrome_paths:
            if os.path.exists(path):
                subprocess.Popen([path])
                return "Opening Google Chrome."

        return "I could not find Google Chrome."

    if app_name in applications:

        subprocess.Popen(applications[app_name], shell=False)

        return f"Opening {app_name}."

    return "Sorry, I don't know that application yet."


def close_application(app_name):

    app_name = app_name.lower().strip()

    applications = {
        "notepad": "notepad.exe",
        "calculator": "CalculatorApp.exe",
        "command prompt": "cmd.exe",
        "file explorer": "explorer.exe",
        "paint": "mspaint.exe",
        "chrome": "chrome.exe"
    }

    process_name = applications.get(app_name)

    if not process_name:
        return "Sorry, I don't know how to close that application yet."

    try:
        result = subprocess.run(
            ["taskkill", "/F", "/IM", process_name],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            return f"Closing {app_name}. You're welcome."

        return f"I couldn't find an open {app_name} window."

    except Exception as error:
        print("Close Application Error:", error)
        return f"I had trouble closing {app_name}."
