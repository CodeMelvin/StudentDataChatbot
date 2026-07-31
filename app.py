"""Flask web app exposing the student data analysis chatbot.

Run locally:
    python app.py            # then open http://localhost:5000

For PythonAnywhere, point the WSGI configuration at wsgi.py instead.
"""

import os
import secrets

from flask import Flask, jsonify, render_template, request

from chatbot.engine import MAX_INPUT_LENGTH, respond

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", secrets.token_hex(32))


@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/suggestions")
def suggestions():
    """Curated example questions shown as quick-reply chips in the UI."""
    return jsonify(
        {
            "suggestions": [
                "Ada berapa siswa?",
                "Siapa yang nilai totalnya paling tinggi?",
                "Siapa yang nilai totalnya paling rendah?",
                "Berapa rata-rata nilai total siswa?",
                "Berapa siswa perempuan?",
                "Berapa siswa laki-laki?",
                "Berapa rata-rata usia siswa?",
                "Siapa yang paling tua usianya?",
                "Siapa yang paling muda usianya?",
                "Siapa yang nilai kuisnya tertinggi?",
                "Siapa yang nilai kuisnya terendah?",
                "Berapa rata-rata nilai kuis?",
                "Siapa yang nilai tugasnya tertinggi?",
                "Siapa yang nilai tugasnya terendah?",
                "Berapa rata-rata nilai tugas?",
                "Siapa yang partisipasinya tertinggi?",
                "Siapa yang partisipasinya terendah?",
                "Berapa rata-rata partisipasi?",
                "Siapa yang kehadirannya tertinggi?",
                "Siapa yang kehadirannya terendah?",
                "Berapa rata-rata kehadiran?",
                "Berapa siswa yang dapat nilai A?",
                "Berapa persen yang lulus?",
                "Siapa yang nilai midtermnya tertinggi?",
                "Berapa rata-rata nilai midterm?",
                "Siapa yang nilai finalnya tertinggi?",
                "Berapa rata-rata nilai final?",
                "Distribusi nilai gimana?",
                "Tampilkan statistik dataset",
                "Halo",
                "Terima kasih",
                "Dadah",
            ]
        }
    )


@app.route("/api/chat", methods=["POST"])
def chat():
    """Handle one chat message. Returns JSON: {"reply": "..."}."""
    data = request.get_json(silent=True) or {}
    message = data.get("message")

    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Pesan tidak boleh kosong."}), 400

    if len(message) > MAX_INPUT_LENGTH:
        return jsonify({"error": f"Pesan terlalu panjang (maksimal {MAX_INPUT_LENGTH} karakter)."}), 400

    return jsonify({"reply": respond(message)})


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
