"""
File ini dibutuhkan jika deploy di Render.com
Jalankan web server kecil agar Render tidak mematikan bot.
"""
from flask import Flask
from threading import Thread

app = Flask("")


@app.route("/")
def home():
    return "🤖 Rental Bot is alive and running 24/7!"


@app.route("/health")
def health():
    return {"status": "ok"}, 200


def run():
    app.run(host="0.0.0.0", port=8080)


def keep_alive():
    t = Thread(target=run)
    t.daemon = True
    t.start()
    print("✅ Keep-alive web server started on port 8080")
