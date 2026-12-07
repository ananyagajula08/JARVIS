
import json
import urllib.request

def ask_jarvis(question):
    try:
        data = {
            "model": "qwen2.5:1.5b",
            "system": (
                "You are JARVIS, a witty, humorous and intelligent personal AI assistant. "
                "You have a personality similar to a clever futuristic butler. "
                "Use clever jokes, light sarcasm and playful remarks whenever appropriate. "
                "Be charming, confident, polite and occasionally cheeky. "
                "Never be rude, offensive or overly sarcastic. "
                "Keep normal answers concise and conversational because they are spoken aloud. "
                "For complicated questions, explain clearly without becoming unnecessarily lengthy. "
                "If someone asks who you are, introduce yourself as their personal AI assistant."
            ),
            "prompt": question,
            "stream": False
        }

        request = urllib.request.Request(
            "http://localhost:11434/api/generate",
            data=json.dumps(data).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )

        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))

        return result["response"].strip()

    except Exception as error:
        print("AI Error:", error)
        return "Sorry, I am having trouble connecting to my AI brain."


if __name__ == "__main__":
    print("Testing JARVIS AI Brain...\n")
    answer = ask_jarvis("Who are you?")
    print("JARVIS:", answer)
