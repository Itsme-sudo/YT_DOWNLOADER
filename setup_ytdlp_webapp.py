import os
import sys
import subprocess
from pathlib import Path


PROJECT = "YTDownloader"


def run(cmd):
    print("\n>", cmd)
    subprocess.check_call(cmd, shell=True)


def write_file(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print("Created:", path)


print("=" * 50)
print("YT-DLP Flask Web App Installer")
print("=" * 50)


# Check Python
if sys.version_info < (3, 10):
    print("Python 3.10+ required")
    sys.exit(1)


base = Path(PROJECT)

base.mkdir(exist_ok=True)

os.chdir(base)


# Create folders

folders = [
    "templates",
    "static",
    "downloads"
]

for folder in folders:
    Path(folder).mkdir(exist_ok=True)


# Create virtual environment

if not Path("venv").exists():

    run(
        f"{sys.executable} -m venv venv"
    )


# Pip path

if os.name == "nt":
    pip = "venv\\Scripts\\pip"
else:
    pip = "venv/bin/pip"


# Install packages

run(
    f"{pip} install flask yt-dlp"
)


# requirements

write_file(
    Path("requirements.txt"),
"""Flask
yt-dlp
"""
)


# Backend

write_file(
Path("app.py"),
r'''
from flask import Flask, render_template, request, jsonify
from yt_dlp import YoutubeDL
import threading


app = Flask(__name__)


status = {
    "state":"Idle",
    "percent":0
}


def progress(d):

    if d["status"] == "downloading":

        total = (
            d.get("total_bytes")
            or d.get("total_bytes_estimate")
        )

        current = d.get(
            "downloaded_bytes",
            0
        )

        if total:
            status["percent"] = round(
                current / total * 100,
                1
            )

        status["state"]="Downloading"


    elif d["status"]=="finished":

        status["state"]="Completed"
        status["percent"]=100



def download(url,audio):

    options={

        "outtmpl":
        "downloads/%(title)s.%(ext)s",

        "progress_hooks":
        [progress]

    }


    if audio:

        options.update({

            "format":"bestaudio",

            "postprocessors":[{

                "key":
                "FFmpegExtractAudio",

                "preferredcodec":
                "mp3"

            }]

        })

    else:

        options["format"]="best"


    with YoutubeDL(options) as ydl:

        ydl.download([url])



@app.route("/")
def index():

    return render_template(
        "index.html"
    )



@app.post("/download")
def start():

    data=request.json

    threading.Thread(

        target=download,

        args=(

            data["url"],

            data["audio"]

        )

    ).start()


    return jsonify(
        {
        "started":True
        }
    )



@app.get("/status")
def get_status():

    return jsonify(status)



app.run(
    host="0.0.0.0",
    port=5000,
    debug=True
)
'''
)



# HTML

write_file(
Path("templates/index.html"),
r'''
<!DOCTYPE html>

<html>

<head>

<title>
YT-DLP Downloader
</title>

<link rel="stylesheet"
href="/static/style.css">

</head>


<body>


<div class="box">


<h1>
YT-DLP Downloader
</h1>


<input id="url"
placeholder="Paste video URL">


<label>

<input type="checkbox"
id="audio">

Audio MP3

</label>


<button onclick="start()">

Download

</button>


<h3 id="status">
Idle
</h3>


<div class="bar">

<div id="progress">

</div>

</div>


</div>


<script src="/static/script.js">

</script>


</body>

</html>
'''
)



# CSS

write_file(
Path("static/style.css"),
r'''
body{

background:#111;

color:white;

font-family:
Arial;

}


.box{

width:450px;

margin:80px auto;

padding:25px;

background:#222;

border-radius:15px;

}


input{

width:100%;

padding:12px;

margin:10px 0;

}


button{

width:100%;

padding:12px;

background:#00aa55;

color:white;

border:0;

cursor:pointer;

}


.bar{

height:20px;

background:#555;

margin-top:20px;

}


#progress{

height:100%;

width:0%;

background:#00ff99;

}
'''
)



# Javascript

write_file(
Path("static/script.js"),
r'''
function start(){

fetch(
"/download",
{

method:"POST",

headers:
{
"Content-Type":
"application/json"
},

body:
JSON.stringify({

url:
document.getElementById(
"url"
).value,


audio:
document.getElementById(
"audio"
).checked

})

}

)

}



setInterval(()=>{


fetch("/status")

.then(
r=>r.json()
)

.then(
data=>{


document.getElementById(
"status"
).innerHTML =
data.state+" "+data.percent+"%";


document.getElementById(
"progress"
).style.width =
data.percent+"%";


}

)


},1000);
'''
)



# Start script

if os.name=="nt":

    runfile="run.bat"

    content="""
@echo off
venv\\Scripts\\python app.py
pause
"""

else:

    runfile="run.sh"

    content="""
#!/bin/bash
venv/bin/python app.py
"""


write_file(
Path(runfile),
content
)


print("\n\nINSTALL COMPLETE")
print("----------------")
print("Project created:", PROJECT)
print()
print("Run:")
print("cd", PROJECT)

if os.name=="nt":
    print("run.bat")
else:
    print("chmod +x run.sh")
    print("./run.sh")

print()
print("Open browser:")
print("http://localhost:5000")
