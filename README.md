# VoxiAI

VoxiAI is a personal AI voice assistant built with Python, Flask, SpeechRecognition, pyttsx3, HTML, CSS, and JavaScript.

## Overview

VoxiAI lets users speak or type naturally and get useful assistant-style responses. It can play music on YouTube, open websites, search the web, save notes, manage tasks, answer simple questions, speak replies out loud, and keep listening hands-free after the microphone is started.

Intro message:

> Hello Kalpana, I am VoxiAI, your personal AI voice assistant. How can I help you today?

## Resume Description

VoxiAI | Python, Flask, SpeechRecognition, pyttsx3, HTML, CSS, JavaScript | Personal Project - 2026

- Developed a web-based AI voice assistant with natural keyword intent detection, speech recognition, text-to-speech, voice/text commands, notes, task management, YouTube music search, website opening, photo gallery support, and continuous listening.
- Built Flask backend APIs and a modern responsive frontend to process conversational commands, maintain command history, and provide friendly assistant-style responses.

## Features

- Modern dashboard UI with dark/light theme toggle
- Voice command input using SpeechRecognition
- Hands-free continuous listening with ON/OFF and Stop Listening controls
- Text command input and live chat history
- Short spoken confirmations with pyttsx3 and browser speech fallback
- Flexible command understanding for casual and polite sentences
- Simple conversation state for follow-up song, note, and task answers
- Notes and tasks saved in local JSON files
- YouTube music search and website opening
- Photo upload and gallery support
- Helpful fallback suggestions instead of weak unknown-command replies
- Beginner-friendly code comments and clear project structure

## Natural Commands VoxiAI Understands

- play music
- play a song
- play the nedhe nedhe song
- play nedhe nedhe on youtube
- can you play coding music for me
- please open google
- open youtube
- search python tutorial
- search web for flask project
- take a note
- save note meeting at 5 pm
- add task complete resume
- show my tasks
- show notes
- what time is it
- tell me today's date
- who are you
- what can you do
- help me
- clear chat

## Tech Stack

- Python
- Flask
- SpeechRecognition
- pyttsx3
- HTML
- CSS
- JavaScript

## Folder Structure

```text
ai-voice-assistant/
|-- app.py
|-- assistant.py
|-- speech_engine.py
|-- command_processor.py
|-- requirements.txt
|-- README.md
|-- data/
|   |-- notes.json
|   |-- tasks.json
|   |-- history.json
|   `-- profile.json
|-- static/
|   |-- css/style.css
|   |-- js/script.js
|   `-- uploads/photos/
`-- templates/
    |-- index.html
    |-- gallery.html
    `-- projects.html
```

## Setup

Install Python from https://www.python.org/downloads/ and select "Add Python to PATH" during installation.

Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
python app.py
```

Open http://127.0.0.1:5000/

## Usage

Click **Mic** once for a single voice command.

Use **Continuous Listening: ON/OFF** for hands-free conversation. VoxiAI will listen, process the command, speak a short reply, and listen again until you click **Stop Listening**. If speech is unclear several times, continuous mode pauses safely.

You can also type commands into the text box and press Enter or Send. Use **Voice Output On/Off** to mute spoken replies.

## Commands to Try in the UI

- hello
- are you there
- who are you
- what can you do
- play the nedhe nedhe song for me
- play song
- nedhe nedhe
- play coding music
- open youtube
- open google
- open linkedin
- open github
- search for python flask project
- take note
- meeting at 5 pm
- take note meeting at 5 pm
- show notes
- add task
- complete resume
- add task complete resume
- show tasks
- open gallery
- count photos
- clear chat

## Notes

If PyAudio installation fails, install a compatible wheel for your Python version or use a microphone-enabled environment.

## Future Improvements

- Add AI model integration for deeper conversations
- Add reminders and calendar support
- Add richer Hindi and Hinglish intent handling
- Add smart suggestions based on recent commands
