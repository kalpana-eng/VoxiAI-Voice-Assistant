"""Speech recognition and text-to-speech helpers."""

import speech_recognition as sr
import pyttsx3


def listen_from_microphone():
    """Capture speech from the microphone and return text."""
    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=8, phrase_time_limit=8)

        text = recognizer.recognize_google(audio)
        return {"status": "success", "text": text}
    except sr.WaitTimeoutError:
        return {"status": "error", "message": "No speech detected. Please try again."}
    except sr.UnknownValueError:
        return {"status": "error", "message": "Speech not recognized. Please speak more clearly."}
    except sr.RequestError:
        return {"status": "error", "message": "Speech service is unavailable right now."}
    except OSError:
        return {"status": "error", "message": "Microphone is not available on this device."}
    except Exception as exc:
        return {"status": "error", "message": f"Voice input failed: {exc}"}


def speak_text(text):
    """Use pyttsx3 to speak a response."""
    try:
        engine = pyttsx3.init()
        engine.setProperty("rate", 135)
        engine.setProperty("volume", 1.0)

        voices = engine.getProperty("voices") or []
        male_keywords = ("david", "mark", "george", "male", "ravi", "heera")
        selected_voice = None

        for voice in voices:
            voice_name = f"{getattr(voice, 'name', '')} {getattr(voice, 'id', '')}".lower()
            if any(keyword in voice_name for keyword in male_keywords):
                selected_voice = voice.id
                break

        if selected_voice:
            engine.setProperty("voice", selected_voice)

        engine.say(text)
        engine.runAndWait()
        return {"status": "success", "message": "Assistant spoke successfully.", "voice": selected_voice or "system-default"}
    except Exception as exc:
        return {"status": "error", "message": f"pyttsx3 is not working: {exc}"}
