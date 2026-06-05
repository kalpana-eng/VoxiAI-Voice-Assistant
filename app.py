"""Flask application entry point for VoxiAI."""

import os
from flask import Flask, jsonify, render_template, request, session

from command_processor import add_history, get_history, process_command
from speech_engine import listen_from_microphone, speak_text

app = Flask(__name__)
app.secret_key = os.environ.get("VOXIAI_SECRET_KEY", "voxiai-dev-secret-key")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/gallery")
def gallery():
    return render_template("gallery.html")


@app.route("/projects")
def projects():
    return render_template("projects.html")


@app.route("/api/command", methods=["POST"])
def api_command():
    payload = request.get_json(silent=True) or {}
    command = payload.get("command", "")
    result = process_command(command, session)
    return jsonify(result)


@app.route("/api/listen", methods=["POST"])
def api_listen():
    result = listen_from_microphone()
    return jsonify(result)


@app.route("/api/speak", methods=["POST"])
def api_speak():
    payload = request.get_json(silent=True) or {}
    text = payload.get("text", "")
    result = speak_text(text)
    return jsonify(result)


@app.route("/api/history", methods=["GET"])
def api_history():
    return jsonify({"history": get_history()})


@app.route("/api/photos", methods=["GET"])
def api_photos():
    photo_dir = os.path.join(app.root_path, "static", "uploads", "photos")
    os.makedirs(photo_dir, exist_ok=True)
    photos = [
        {"name": name, "path": f"/static/uploads/photos/{name}"}
        for name in os.listdir(photo_dir)
        if os.path.isfile(os.path.join(photo_dir, name))
    ]
    return jsonify({"photos": photos})


@app.route("/api/upload-photo", methods=["POST"])
def api_upload_photo():
    if "photo" not in request.files:
        return jsonify({"status": "error", "message": "No file uploaded."}), 400

    file = request.files["photo"]
    if file.filename == "":
        return jsonify({"status": "error", "message": "Please choose a valid image file."}), 400

    upload_dir = os.path.join(app.root_path, "static", "uploads", "photos")
    os.makedirs(upload_dir, exist_ok=True)

    file_path = os.path.join(upload_dir, file.filename)
    file.save(file_path)

    return jsonify({"status": "success", "message": "Photo uploaded successfully.", "path": f"/static/uploads/photos/{file.filename}"})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
