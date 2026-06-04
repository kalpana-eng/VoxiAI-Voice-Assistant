# AI Voice Assistant Web App

AI Voice Assistant Web App is a personal project built with Python, Flask, SpeechRecognition, pyttsx3, HTML, CSS, and JavaScript.

## Overview
This project creates a modern web-based voice assistant that lets you:
- speak or type commands
- receive voice responses
- play music/search YouTube
- open websites
- save notes and tasks
- upload and view photos in a gallery
- use quick action buttons and chat history

## Resume Description
AI Voice Assistant Web App | Python, Flask, SpeechRecognition, pyttsx3, HTML, CSS, JavaScript | Personal Project – 2025

- Developed a web-based AI voice assistant with speech recognition, text-to-speech, voice/text commands, notes, task management, YouTube music search, website opening, and photo gallery support.
- Built Flask backend APIs and a modern responsive frontend to process user commands, maintain command history, and provide interactive assistant-style responses.

## Features
- Modern dashboard UI with dark/light theme toggle
- Voice command input using SpeechRecognition
- Text command input and chat history
- Text-to-speech responses with pyttsx3
- Notes and tasks memory
- YouTube music search and website opening
- Photo upload and gallery support
- Helpful command suggestions and quick actions

## Tech Stack
- Python
- Flask
- SpeechRecognition
- pyttsx3
- HTML
- CSS
- JavaScript

## Folder Structure
ai-voice-assistant/
├── app.py
├── assistant.py
├── speech_engine.py
├── command_processor.py
├── requirements.txt
├── README.md
├── data/
│   ├── notes.json
│   ├── tasks.json
│   └── history.json
├── static/
│   ├── css/style.css
│   ├── js/script.js
│   ├── images/assistant-avatar.png
│   └── uploads/photos/
└── templates/
    ├── index.html
    └── gallery.html

## Install Python
1. Download Python from https://www.python.org/downloads/
2. During installation, select Add Python to PATH.

## Create a Virtual Environment
python -m venv venv

## Activate the Environment
- Windows: venv\Scripts\activate
- macOS/Linux: source venv/bin/activate

## Install Dependencies
pip install -r requirements.txt

> Note: If PyAudio installation fails, install the wheel version from https://www.lfd.uci.edu/~gohlke/pythonlibs/ or use a microphone-enabled environment.

## Run the App
python app.py

Open http://127.0.0.1:5000/

## How to Use Voice Commands
1. Click the microphone button.
2. Speak a command such as "open youtube" or "play coding music".
3. The app will show the recognized text and answer in the chat panel.

## Sample Commands
- hello
- who are you
- what can you do
- open google
- open youtube
- search for Python tutorial
- play coding music
- take note meeting at 5 PM
- show notes
- add task complete resume
- show tasks
- what time is it
- show gallery
- count photos
- clear chat

## Screenshots Placeholder
Add screenshots in the future to showcase:
- Dashboard view
- Voice command response
- Gallery page

## Future Improvements
- Add AI model integration
- Add calendar reminders
- Add multi-language support
- Add smart suggestions and personalization

## Tips for Portfolio
- Keep the app clean and easy to explain
- Record a short demo video
- Add screenshots of the dashboard and gallery
- Mention the voice and photo features in your resume
