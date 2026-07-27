from flask import Flask, render_template, request, jsonify
from yt_dlp import YoutubeDL
import threading

app = Flask(__name__)

progress = {"status": "Idle", "percent": 0}

def hook(d):
    if d["status"] == "downloading":
        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        downloaded = d.get("downloaded_bytes", 0)

        if total:
            progress["percent"] = round(downloaded / total * 100, 1)

        progress["status"] = "Downloading"

    elif d["status"] == "finished":
        progress["status"] = "Finished"
        progress["percent"] = 100


def download(url, audio):
    ydl_opts = {
        "progress_hooks": [hook]
    }

    if audio:
        ydl_opts.update({
            "format": "bestaudio",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3"
            }]
        })
    else:
        ydl_opts["format"] = "best"

    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/download", methods=["POST"])
def start():
    data = request.json

    threading.Thread(
        target=download,
        args=(data["url"], data["audio"])
    ).start()

    return jsonify(success=True)


@app.route("/progress")
def get_progress():
    return jsonify(progress)


if __name__ == "__main__":
    app.run(debug=True)
