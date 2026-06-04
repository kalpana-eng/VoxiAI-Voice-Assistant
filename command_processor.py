"""Process user commands and generate assistant responses."""

import json
import os
import webbrowser
from datetime import datetime

from assistant import about_project, get_basic_response, get_current_time_info, help_response

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")
NOTES_FILE = os.path.join(DATA_DIR, "notes.json")
TASKS_FILE = os.path.join(DATA_DIR, "tasks.json")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")
PROFILE_FILE = os.path.join(DATA_DIR, "profile.json")


def ensure_data_files():
    os.makedirs(DATA_DIR, exist_ok=True)
    for path in (NOTES_FILE, TASKS_FILE, HISTORY_FILE):
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as file:
                json.dump([], file, indent=2)
    if not os.path.exists(PROFILE_FILE):
        with open(PROFILE_FILE, "w", encoding="utf-8") as file:
            json.dump({}, file, indent=2)


def load_json(path):
    ensure_data_files()
    with open(path, "r", encoding="utf-8") as file:
        try:
            return json.load(file)
        except json.JSONDecodeError:
            return []


def save_json(path, data):
    ensure_data_files()
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def add_history(command, response):
    ensure_data_files()
    history = load_json(HISTORY_FILE)
    history.append({"command": command, "response": response, "time": datetime.now().strftime("%H:%M:%S")})
    save_json(HISTORY_FILE, history[-20:])
    return history[-20:]


def get_history():
    return load_json(HISTORY_FILE)


def get_profile():
    profile = load_json(PROFILE_FILE)
    return profile if isinstance(profile, dict) else {}


def save_profile(profile):
    ensure_data_files()
    with open(PROFILE_FILE, "w", encoding="utf-8") as file:
        json.dump(profile, file, indent=2)


def clean_name(name):
    words_to_remove = {"hai", "he", "is", "please", "bro", "yaar", "ok", "okay"}
    cleaned = " ".join(word for word in name.replace(".", " ").replace(",", " ").split() if word.lower() not in words_to_remove)
    return cleaned.strip().title()


def extract_name(text):
    name_patterns = [
        "my name is ",
        "remember my name is ",
        "call me ",
        "i am ",
        "i'm ",
        "mera naam ",
        "meri name ",
        "mera name ",
    ]
    for pattern in name_patterns:
        if pattern in text:
            possible_name = text.split(pattern, 1)[1]
            for stop_word in (" and ", " but ", " hai ", " he ", " please "):
                possible_name = possible_name.split(stop_word, 1)[0]
            return clean_name(possible_name)
    return ""


def process_command(command):
    """Process a spoken or typed command and return assistant payload."""
    if not command or not str(command).strip():
        return {"status": "error", "response": "Please enter a command first.", "action": "empty"}

    text = str(command).strip().lower()
    profile = get_profile()
    remembered_name = extract_name(text)
    if remembered_name and len(remembered_name) <= 40:
        profile["name"] = remembered_name
        save_profile(profile)
        reply = f"Got it. I will remember your name as {remembered_name}."
        add_history(command, reply)
        return {"status": "success", "response": reply, "action": "memory"}

    response = get_basic_response(command, profile)
    if response:
        add_history(command, response)
        return {"status": "success", "response": response, "action": "chat"}

    if text.startswith("open "):
        site = text.replace("open ", "", 1)
        url_map = {
            "google": "https://www.google.com",
            "youtube": "https://www.youtube.com",
            "linkedin": "https://www.linkedin.com",
            "github": "https://github.com",
            "resumefloat.com": "https://www.resumefloat.com",
        }
        target = url_map.get(site, site if site.startswith("http") else f"https://www.google.com/search?q={site.replace(' ', '+')}")
        webbrowser.open(target)
        add_history(command, f"Opened {site} in your browser.")
        return {"status": "success", "response": f"Opened {site} in your browser.", "action": "website"}

    if text.startswith("search for ") or text.startswith("search web for "):
        query = text.replace("search for ", "", 1).replace("search web for ", "", 1)
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open(url)
        add_history(command, f"Searching the web for {query}.")
        return {"status": "success", "response": f"Searching the web for {query}.", "action": "search"}

    if text in {"play music", "play song", "play relaxing music", "play coding music", "play song on youtube"}:
        query = "coding music" if text.endswith("music") or "coding" in text else "relaxing music"
        url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
        webbrowser.open(url)
        add_history(command, f"Opened YouTube search for {query}.")
        return {"status": "success", "response": f"Opened YouTube search for {query}.", "action": "music"}

    if text.startswith("take note ") or text.startswith("save note "):
        note = text.replace("take note ", "", 1).replace("save note ", "", 1)
        notes = load_json(NOTES_FILE)
        notes.append({"text": note, "time": datetime.now().strftime("%Y-%m-%d %H:%M")})
        save_json(NOTES_FILE, notes)
        add_history(command, f"Saved note: {note}")
        return {"status": "success", "response": f"Saved note: {note}", "action": "note"}

    if text in {"show notes", "show my notes", "open notes"}:
        notes = load_json(NOTES_FILE)
        if not notes:
            add_history(command, "You do not have any saved notes yet.")
            return {"status": "success", "response": "You do not have any saved notes yet.", "action": "note"}
        text_list = "\n".join(f"• {item['text']} ({item['time']})" for item in notes[-5:])
        add_history(command, text_list)
        return {"status": "success", "response": text_list, "action": "note"}

    if text.startswith("add task "):
        task = text.replace("add task ", "", 1)
        tasks = load_json(TASKS_FILE)
        tasks.append({"task": task, "done": False, "time": datetime.now().strftime("%Y-%m-%d %H:%M")})
        save_json(TASKS_FILE, tasks)
        add_history(command, f"Added task: {task}")
        return {"status": "success", "response": f"Added task: {task}", "action": "task"}

    if text in {"show tasks", "open tasks", "show my tasks"}:
        tasks = load_json(TASKS_FILE)
        if not tasks:
            add_history(command, "No tasks yet.")
            return {"status": "success", "response": "No tasks yet.", "action": "task"}
        lines = "\n".join(f"• {item['task']} [{'done' if item['done'] else 'pending'}]" for item in tasks)
        add_history(command, lines)
        return {"status": "success", "response": lines, "action": "task"}

    if text.startswith("mark task done "):
        task_name = text.replace("mark task done ", "", 1)
        tasks = load_json(TASKS_FILE)
        updated = False
        for item in tasks:
            if task_name in item["task"]:
                item["done"] = True
                updated = True
        save_json(TASKS_FILE, tasks)
        reply = "Task marked done." if updated else "I could not find that task."
        add_history(command, reply)
        return {"status": "success", "response": reply, "action": "task"}

    if text in {"clear tasks", "clear my tasks"}:
        save_json(TASKS_FILE, [])
        add_history(command, "Cleared all tasks.")
        return {"status": "success", "response": "Cleared all tasks.", "action": "task"}

    if text in {"what time is it", "current time", "what is the time"}:
        time_info = get_current_time_info()
        reply = f"The current time is {time_info['time']}."
        add_history(command, reply)
        return {"status": "success", "response": reply, "action": "time"}

    if text in {"what is today", "what is today’s date", "current date", "what date is it"}:
        time_info = get_current_time_info()
        reply = f"Today is {time_info['date']}."
        add_history(command, reply)
        return {"status": "success", "response": reply, "action": "time"}

    if text in {"show photos", "open gallery", "show gallery", "count photos", "show latest photo"}:
        photo_dir = os.path.join(BASE_DIR, "static", "uploads", "photos")
        photos = [name for name in os.listdir(photo_dir) if os.path.isfile(os.path.join(photo_dir, name))]
        if text == "count photos":
            reply = f"You have {len(photos)} photo(s) in your gallery."
        elif text in {"show latest photo", "open gallery", "show gallery", "show photos"}:
            reply = f"Gallery ready with {len(photos)} photo(s). Open the gallery page to view them." if photos else "No photos uploaded yet."
        else:
            reply = "Gallery is ready."
        add_history(command, reply)
        return {"status": "success", "response": reply, "action": "photo"}

    if text in {"help me", "show commands", "help", "commands"}:
        add_history(command, help_response())
        return {"status": "success", "response": help_response(), "action": "help"}

    if text in {"clear chat", "clear history"}:
        save_json(HISTORY_FILE, [])
        add_history(command, "Chat history cleared.")
        return {"status": "success", "response": "Chat history cleared.", "action": "clear"}

    if text in {"about this project", "about project"}:
        add_history(command, about_project())
        return {"status": "success", "response": about_project(), "action": "about"}

    if text in {"refresh", "reload"}:
        add_history(command, "Refreshed the assistant page.")
        return {"status": "success", "response": "Refreshed the assistant page.", "action": "refresh"}

    add_history(command, "I am not sure how to help with that yet. Try a different command.")
    return {"status": "error", "response": "I am not sure how to help with that yet. Try a different command.", "action": "unknown"}
