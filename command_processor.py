"""Process natural user commands and generate VoxiAI responses."""

import json
import os
import re
import webbrowser
from datetime import datetime

from assistant import about_project, get_basic_response, get_current_time_info, help_response

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")
NOTES_FILE = os.path.join(DATA_DIR, "notes.json")
TASKS_FILE = os.path.join(DATA_DIR, "tasks.json")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")
PROFILE_FILE = os.path.join(DATA_DIR, "profile.json")

FALLBACK_SUGGESTIONS = [
    "Play music",
    "Open YouTube",
    "Search Python tutorial",
    "Take note",
    "Show tasks",
]

COMMON_WEBSITES = {
    "google": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "gmail": "https://mail.google.com",
    "mail": "https://mail.google.com",
    "linkedin": "https://www.linkedin.com",
    "github": "https://github.com",
    "chatgpt": "https://chatgpt.com",
    "resumefloat": "https://www.resumefloat.com",
    "resumefloat.com": "https://www.resumefloat.com",
}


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
            return {} if path == PROFILE_FILE else []


def save_json(path, data):
    ensure_data_files()
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def add_history(command, response):
    ensure_data_files()
    history = load_json(HISTORY_FILE)
    history.append({"command": command, "response": response, "time": datetime.now().strftime("%H:%M:%S")})
    save_json(HISTORY_FILE, history[-30:])
    return history[-30:]


def get_history():
    return load_json(HISTORY_FILE)


def get_profile():
    profile = load_json(PROFILE_FILE)
    return profile if isinstance(profile, dict) else {}


def save_profile(profile):
    save_json(PROFILE_FILE, profile)


def normalize_command(command):
    """Lowercase and simplify command text before intent detection."""
    text = str(command).strip().lower()
    text = text.replace("â€™", "'").replace("’", "'").replace("`", "'")
    text = re.sub(r"[^a-z0-9\s'.:/-]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def remove_polite_words(text):
    """Remove filler words so polite and casual commands still match."""
    cleaned = f" {text} "
    polite_phrases = [
        "could you please",
        "can you please",
        "would you please",
        "please can you",
        "please",
        "can you",
        "could you",
        "would you",
        "for me",
        "kindly",
        "hey voxiai",
        "hi voxiai",
        "hello voxiai",
        "voxiai",
        "assistant",
    ]
    for phrase in polite_phrases:
        cleaned = cleaned.replace(f" {phrase} ", " ")
    return re.sub(r"\s+", " ", cleaned).strip()


def title_query(text):
    """Format a short command subject for friendly display."""
    return " ".join(word.capitalize() for word in text.split())


def plus_query(text):
    return re.sub(r"\s+", "+", text.strip())


def open_url(url):
    """Open a browser action from a detected command."""
    webbrowser.open(url)


def build_payload(command, response, action="chat", voice=None, suggestions=None, should_open=None):
    """Create a consistent response object for the frontend."""
    if action != "clear":
        add_history(command, response)
    payload = {
        "status": "success",
        "response": response,
        "voice_response": voice or response,
        "action": action,
    }
    if suggestions:
        payload["suggestions"] = suggestions
    if should_open:
        payload["open"] = should_open
    return payload


def clean_name(name):
    words_to_remove = {"hai", "he", "is", "please", "bro", "yaar", "ok", "okay"}
    cleaned = " ".join(
        word for word in name.replace(".", " ").replace(",", " ").split()
        if word.lower() not in words_to_remove
    )
    return cleaned.strip().title()


def extract_name(text):
    name_patterns = [
        "remember my name is ",
        "my name is ",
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


def extract_after_any(text, prefixes):
    for prefix in prefixes:
        if text.startswith(prefix):
            return text.replace(prefix, "", 1).strip()
    return ""


def clean_subject(text, removable_words):
    words = [word for word in text.split() if word not in removable_words]
    return re.sub(r"\s+", " ", " ".join(words)).strip()


def website_target(site):
    """Return a direct website URL for common sites, otherwise search Google."""
    site = site.strip().replace(" dot ", ".")
    site = re.sub(r"\s+", " ", site)
    if site in COMMON_WEBSITES:
        return COMMON_WEBSITES[site]
    if site.startswith(("http://", "https://")):
        return site
    if "." in site and " " not in site:
        return f"https://{site}"
    return f"https://www.google.com/search?q={plus_query(site)}"


def extract_music_query(text):
    """Extract a YouTube query from flexible play commands."""
    query = text.split("play", 1)[1].strip() if "play" in text else text
    query = query.replace(" on youtube", " ").replace(" in youtube", " ")
    query = remove_polite_words(query)
    query = clean_subject(query, {"the", "a", "an", "song"})
    if query == "music":
        return ""
    return query


def save_note_payload(command, note):
    notes = load_json(NOTES_FILE)
    notes.append({"text": note, "time": datetime.now().strftime("%Y-%m-%d %H:%M")})
    save_json(NOTES_FILE, notes)
    return build_payload(command, f"Note saved: {note}", "note", "Note saved.")


def add_task_payload(command, task):
    tasks = load_json(TASKS_FILE)
    tasks.append({"task": task, "done": False, "time": datetime.now().strftime("%Y-%m-%d %H:%M")})
    save_json(TASKS_FILE, tasks)
    return build_payload(command, f"Task added: {task}", "task", "Task added.")


def handle_pending_intent(command, clean_text, user_session):
    """Use the next user message after VoxiAI asks a follow-up question."""
    pending_intent = user_session.pop("pending_intent", None) if user_session is not None else None
    if not pending_intent:
        return None

    if pending_intent == "music":
        query = clean_subject(clean_text, {"the", "a", "an", "song"})
        if not query:
            user_session["pending_intent"] = "music"
            return build_payload(command, "Which song would you like me to play?", "music", "Which song?")
        open_url(f"https://www.youtube.com/results?search_query={plus_query(query + ' song')}")
        return build_payload(
            command,
            f"Sure, playing {title_query(query)} on YouTube.",
            "music",
            f"Playing {query}.",
            should_open=f"https://www.youtube.com/results?search_query={plus_query(query + ' song')}",
        )

    if pending_intent == "note":
        return save_note_payload(command, clean_text)

    if pending_intent == "task":
        return add_task_payload(command, clean_text)

    return None


def process_command(command, user_session=None):
    """Process a spoken or typed command and return an assistant payload."""
    if not command or not str(command).strip():
        return {"status": "error", "response": "Please enter a command first.", "action": "empty"}

    text = normalize_command(command)
    clean_text = remove_polite_words(text)
    profile = get_profile()

    pending_response = handle_pending_intent(command, clean_text, user_session)
    if pending_response:
        return pending_response

    if clean_text in {"clear chat", "clear history"}:
        save_json(HISTORY_FILE, [])
        if user_session is not None:
            user_session.pop("pending_intent", None)
        return {"status": "success", "response": "Chat history cleared.", "voice_response": "Chat cleared.", "action": "clear"}

    remembered_name = extract_name(clean_text)
    if remembered_name and len(remembered_name) <= 40:
        profile["name"] = remembered_name
        save_profile(profile)
        return build_payload(
            command,
            f"Got it. I will remember your name as {remembered_name}.",
            "memory",
            "Name saved.",
        )

    response = get_basic_response(text, profile) or get_basic_response(clean_text, profile)
    if response:
        voice = response
        if "what can you do" in clean_text or "help" in clean_text:
            voice = "I can play music, open websites, search Google, take notes, manage tasks, show photos, and tell the time."
        return build_payload(command, response, "chat", voice)

    if any(phrase in clean_text for phrase in {"show photos", "open gallery", "show gallery", "count photos", "show latest photo"}):
        photo_dir = os.path.join(BASE_DIR, "static", "uploads", "photos")
        os.makedirs(photo_dir, exist_ok=True)
        photos = sorted(
            [name for name in os.listdir(photo_dir) if os.path.isfile(os.path.join(photo_dir, name))],
            key=lambda name: os.path.getmtime(os.path.join(photo_dir, name)),
            reverse=True,
        )
        if "count photos" in clean_text:
            reply = f"You have {len(photos)} photo(s) in your gallery."
            voice = reply
            open_target = None
        elif photos:
            reply = f"Gallery ready with {len(photos)} photo(s). Latest photo: {photos[0]}."
            voice = "Opening gallery."
            open_target = "/gallery"
        else:
            reply = "Your gallery is empty. You can upload photos from the photo section."
            voice = "Your gallery is empty."
            open_target = None
        return build_payload(command, reply, "photo", voice, should_open=open_target)

    if "open" in clean_text and any(phrase in clean_text for phrase in {"open ", "open website ", "open site "}):
        site = clean_text.split("open", 1)[1].replace("website", "").replace("site", "").strip()
        if site:
            url = website_target(site)
            open_url(url)
            return build_payload(command, f"Opening {title_query(site)}.", "website", f"Opening {site}.", should_open=url)

    search_query = ""
    if clean_text.startswith(("search ", "google ", "find ")):
        search_query = clean_text
        for prefix in ("search web for ", "search for ", "search web ", "search ", "google ", "find "):
            search_query = search_query.replace(prefix, "", 1)
    elif "search web for " in clean_text:
        search_query = clean_text.split("search web for ", 1)[1]
    if search_query.strip():
        query = search_query.strip()
        url = f"https://www.google.com/search?q={plus_query(query)}"
        open_url(url)
        return build_payload(command, f"Searching Google for {query}.", "search", f"Searching for {query}.", should_open=url)

    if "play" in clean_text:
        query = extract_music_query(clean_text)
        if not query:
            if user_session is not None:
                user_session["pending_intent"] = "music"
            return build_payload(command, "Which song would you like me to play?", "music", "Which song?")
        youtube_query = query if "music" in query else f"{query} song"
        url = f"https://www.youtube.com/results?search_query={plus_query(youtube_query)}"
        open_url(url)
        return build_payload(
            command,
            f"Sure, playing {title_query(query)} on YouTube.",
            "music",
            f"Playing {query}.",
            should_open=url,
        )

    if clean_text in {"take a note", "take note", "save note", "new note", "note"}:
        if user_session is not None:
            user_session["pending_intent"] = "note"
        return build_payload(command, "What note should I save?", "note", "What note should I save?")

    note = extract_after_any(clean_text, ["take note ", "take a note ", "save note ", "note "])
    if note:
        return save_note_payload(command, note)

    if ("show" in clean_text and "note" in clean_text) or clean_text in {"open notes", "read notes"}:
        notes = load_json(NOTES_FILE)
        if not notes:
            return build_payload(command, "You do not have any saved notes yet.", "note")
        reply = "\n".join(f"- {item['text']} ({item['time']})" for item in notes[-5:])
        return build_payload(command, reply, "note", "Here are your latest notes.")

    if clean_text in {"add task", "create task", "save task", "task"}:
        if user_session is not None:
            user_session["pending_intent"] = "task"
        return build_payload(command, "What task should I add?", "task", "What task should I add?")

    task = extract_after_any(clean_text, ["add task ", "create task ", "save task ", "task "])
    if task:
        return add_task_payload(command, task)

    if ("show" in clean_text and "task" in clean_text) or clean_text in {"open tasks", "list tasks", "read tasks"}:
        tasks = load_json(TASKS_FILE)
        if not tasks:
            return build_payload(command, "No tasks yet.", "task")
        reply = "\n".join(f"- {item['task']} [{'done' if item['done'] else 'pending'}]" for item in tasks)
        return build_payload(command, reply, "task", "Here are your tasks.")

    if clean_text.startswith("mark task done ") or clean_text.startswith("complete task "):
        task_name = clean_text.replace("mark task done ", "", 1).replace("complete task ", "", 1)
        tasks = load_json(TASKS_FILE)
        updated = False
        for item in tasks:
            if task_name in item["task"].lower():
                item["done"] = True
                updated = True
        save_json(TASKS_FILE, tasks)
        reply = "Task marked done." if updated else "I could not find that task."
        return build_payload(command, reply, "task")

    if clean_text in {"clear tasks", "clear my tasks", "delete tasks"}:
        save_json(TASKS_FILE, [])
        return build_payload(command, "Cleared all tasks.", "task", "Tasks cleared.")

    if "time" in clean_text and any(word in clean_text for word in {"what", "current", "tell", "now", "is"}):
        time_info = get_current_time_info()
        return build_payload(command, f"The current time is {time_info['time']}.", "time")

    if "date" in clean_text or "today" in clean_text:
        time_info = get_current_time_info()
        return build_payload(command, f"Today is {time_info['date']}.", "time")

    if clean_text in {"about this project", "about project"}:
        return build_payload(command, about_project(), "about")

    if clean_text in {"refresh", "reload"}:
        return build_payload(command, "Refreshed the assistant page.", "refresh")

    reply = (
        "I did not fully understand that. You can ask me to play music, open a website, "
        "search Google, take notes, show tasks, or open the gallery."
    )
    return build_payload(command, reply, "fallback", "I did not fully understand that.", FALLBACK_SUGGESTIONS)
