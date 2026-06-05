"""Basic conversational replies and help text for VoxiAI."""

from datetime import datetime

ASSISTANT_NAME = "VoxiAI"
INTRO_MESSAGE = "Hello Kalpana, I am VoxiAI, your personal AI voice assistant. How can I help you today?"


def about_project():
    return (
        f"My name is {ASSISTANT_NAME}. I am a natural, bilingual AI voice assistant built as a Flask-based personal project. "
        "I can speak with you, remember your name, open websites, search the web, save notes, manage tasks, "
        "play music on YouTube, answer simple questions, and help with daily commands."
    )


def help_response():
    return (
        "I can play songs, open websites, search the web, take notes, manage tasks, show photos, "
        "tell time and date, and answer basic questions. Try: play nedhe nedhe song, open YouTube, "
        "search Python tutorial, take note meeting at 5 PM, add task complete resume, show tasks, or open gallery."
    )


def is_hindi_or_hinglish(text):
    hindi_words = {
        "namaste", "kaise", "kaisi", "ho", "hai", "haan", "nahi", "mera", "meri",
        "naam", "batao", "tum", "aap", "kya", "madad", "shukriya", "dhanyavaad"
    }
    return any(word in text for word in hindi_words)


def get_basic_response(command, profile=None):
    """Return friendly replies for common greetings and questions."""
    text = command.strip().lower()
    profile = profile or {}
    user_name = profile.get("name")
    is_hinglish = is_hindi_or_hinglish(text)

    if any(phrase in text for phrase in {"what is your name", "your name", "what's your name", "tell me your name", "tumhara naam", "aapka naam"}):
        if is_hinglish:
            return f"Mera naam {ASSISTANT_NAME} hai. Main aapka personal AI voice assistant hoon."
        return f"My name is {ASSISTANT_NAME}. I am your personal AI voice assistant."
    if any(phrase in text for phrase in {"what is my name", "do you remember my name", "mera naam kya", "my name?"}):
        if user_name:
            return f"Yes, I remember. Your name is {user_name}."
        return "I do not know your name yet. Say: remember my name is Kalpana."
    if any(phrase in text for phrase in {"how are you", "how r u", "kaise ho", "kaisi ho"}):
        if is_hinglish:
            return f"Main badhiya hoon{f', {user_name}' if user_name else ''}. Aap bataiye, aaj main aapki kis kaam mein help karun?"
        return f"I am doing well{f', {user_name}' if user_name else ''}. Tell me what you want to do, and I will help."
    if any(phrase in text for phrase in {"are you there", "you there", "are you listening"}):
        return f"Yes{f', {user_name}' if user_name else ''}. I am here and ready to help."
    if any(phrase in text for phrase in {"hello", "hi", "hey", "namaste", "good morning", "good evening"}):
        if is_hinglish:
            return f"Namaste{f' {user_name}' if user_name else ''}. Main {ASSISTANT_NAME} hoon, aapka personal AI voice assistant. Aap bataiye, main kaise madad kar sakta hoon?"
        if user_name and user_name.lower() != "kalpana":
            return f"Hello {user_name}. I am {ASSISTANT_NAME}, your personal AI voice assistant. How can I help you today?"
        return INTRO_MESSAGE
    if any(phrase in text for phrase in {"who are you", "what are you", "tum kaun ho", "aap kaun ho"}):
        return about_project()
    if any(phrase in text for phrase in {"what can you do", "help me", "show commands", "help", "commands", "kya kar sakte ho", "madad"}):
        return help_response()
    if any(phrase in text for phrase in {"thank you", "thanks", "shukriya", "dhanyavaad"}):
        return f"You are welcome{f', {user_name}' if user_name else ''}. I am happy to help."
    if any(phrase in text for phrase in {"ok", "okay", "oohk", "ohk", "are oohk", "alright", "fine"}):
        return "Okay, I am listening. Tell me what you want to do next."
    if any(phrase in text for phrase in {"goodbye", "bye", "exit", "alvida"}):
        return f"Goodbye{f', {user_name}' if user_name else ''}. I will be here when you need me again."
    if any(phrase in text for phrase in {"you are not speaking", "i want you to speak", "speak to me"}):
        return "Voice output is ready. Keep Voice Output On, then send a command and I will speak the reply naturally."
    if text.startswith("about"):
        return about_project()
    return None


def get_current_time_info():
    now = datetime.now()
    return {
        "time": now.strftime("%I:%M %p"),
        "date": now.strftime("%A, %d %B %Y"),
    }
