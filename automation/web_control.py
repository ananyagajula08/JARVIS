
import webbrowser
from urllib.parse import quote_plus


def open_website(site_name):

    site_name = site_name.lower().strip()

    websites = {
        "google": "https://www.google.com",
        "youtube": "https://www.youtube.com",
        "gmail": "https://mail.google.com",
        "instagram": "https://www.instagram.com",
        "facebook": "https://www.facebook.com",
        "github": "https://github.com",
        "linkedin": "https://www.linkedin.com",
        "chatgpt": "https://chatgpt.com"
    }

    if site_name in websites:

        webbrowser.open(websites[site_name])
        return f"Opening {site_name}."

    return "Sorry, I don't know that website yet."


def search_google(query):

    search_url = "https://www.google.com/search?q=" + quote_plus(query)

    webbrowser.open(search_url)

    return f"Searching Google for {query}."
