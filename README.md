# J.A.R.V.I.S. – Personal AI Voice Assistant

J.A.R.V.I.S. is a Python-based personal AI voice assistant inspired by Iron Man's JARVIS. It listens for voice commands, responds naturally, controls system applications, and provides an interactive futuristic dashboard.

## Features

- **Wake Word Detection:** Activates when you say "Hey Jarvis".
- **Voice Interaction:** Recognizes voice commands and responds using text-to-speech.
- **Local AI Brain:** Uses Ollama with the Qwen2.5 1.5B model for AI-powered conversations.
- **Continuous Conversation:** Interacts with the user without requiring the wake word for every command.
- **Voice Interruption:** Allows the user to interrupt JARVIS while it is speaking.
- **Voice Identity:** Uses voice calibration to personalize how JARVIS addresses the user.
- **Persistent Memory:** Stores, recalls, and forgets information using SQLite.
- **Application Control:** Opens and closes Windows applications.
- **Web Automation:** Opens websites and performs Google searches.
- **System Control:** Controls volume, Wi-Fi, screenshots, and computer locking.
- **Futuristic GUI:** Features an Iron Man-inspired dashboard with an animated Arc Reactor and voice visualizer.

## Technologies Used

- Python
- SpeechRecognition
- PyAudio
- OpenWakeWord
- Ollama
- Qwen2.5 1.5B
- Edge TTS
- Pygame
- PySide6
- SQLite
- NumPy
- Praat-Parselmouth
- Pycaw

## Requirements

- Windows 10 or Windows 11
- Python 3.11
- Microphone and speakers
- Internet connection for speech recognition and Edge TTS
- Ollama installed locally

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/ananyagajula08/JARVIS.git
cd JARVIS
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Install Ollama and download the AI model

Install Ollama from https://ollama.com/

Then run:

```bash
ollama pull qwen2.5:1.5b
```

Make sure Ollama is running before starting JARVIS.

### 6. Run JARVIS

```bash
python jarvis_wake_integration.py
```

## Project Structure

```text
JARVIS/
│
├── automation/       # Application, web, and system automation
├── config/           # Configuration files
├── core/             # AI brain and core logic
├── database/         # Persistent memory
├── features/         # Additional assistant features
├── gui/              # Graphical dashboard
├── interface/        # User interface components
├── voice/            # Voice-related modules
│
├── jarvis_wake_integration.py
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Future Improvements

- More advanced AI capabilities
- Additional system automation
- Improved voice recognition
- Enhanced dashboard animations and interactions

## Version

**J.A.R.V.I.S. Version 1.0**

Built as a personal AI voice assistant project using Python and free, locally running AI tools.
