
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "jarvis_memory.db"


def connect():
    return sqlite3.connect(DB_PATH)


def initialize_memory():
    with connect() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                information TEXT NOT NULL UNIQUE
            )
        """)


def save_memory(information):
    information = information.strip()

    if not information:
        return "I didn't hear what you wanted me to remember."

    try:
        with connect() as connection:
            connection.execute(
                "INSERT INTO memories (information) VALUES (?)",
                (information,)
            )
        return "I'll remember that."

    except sqlite3.IntegrityError:
        return "I already remember that."


def get_memories():
    with connect() as connection:
        rows = connection.execute(
            "SELECT information FROM memories ORDER BY id"
        ).fetchall()

    return [row[0] for row in rows]


def forget_memory(information):
    with connect() as connection:
        cursor = connection.execute(
            "DELETE FROM memories WHERE information = ?",
            (information.strip(),)
        )

    if cursor.rowcount:
        return "I've removed that from my memory."

    return "I couldn't find that memory."


initialize_memory()


if __name__ == "__main__":

    print("Testing JARVIS Memory...\n")

    print(save_memory("My favourite colour is blue."))
    print(save_memory("I prefer short answers."))

    print("\nWhat JARVIS remembers:")

    for memory in get_memories():
        print("-", memory)

    print("\nTesting forget function:")

    print(forget_memory("My favourite colour is blue."))

    print("\nUpdated memories:")

    for memory in get_memories():
        print("-", memory)
