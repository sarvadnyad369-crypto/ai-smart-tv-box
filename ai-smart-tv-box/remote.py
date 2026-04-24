from flask import Flask, request
import os
import time
import subprocess

app = Flask(__name__)

def run(cmd):
    subprocess.Popen(cmd, shell=True)

def stop_ai():
    os.system("pkill -f ai_ui_v3.py")

def stop_browser():
    os.system("pkill -f chromium")
    os.system("pkill -f chromium-browser")

@app.route("/")
def home():
    return """
    <html>
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>AI SMART TV BOX</title>
        <style>
            body {
                background:#0f172a;
                color:white;
                font-family:Arial;
                text-align:center;
                padding:15px;
            }
            h2 { color:#67e8f9; }
            button {
                width:85px;
                height:58px;
                margin:5px;
                font-size:17px;
                border-radius:12px;
                background:#06b6d4;
                color:white;
                border:0;
                font-weight:bold;
            }
            .big {
                width:90%;
                height:60px;
                font-size:20px;
            }
            .danger { background:#ef4444; }
            .media { background:#8b5cf6; }
            input {
                width:90%;
                padding:14px;
                margin:10px;
                font-size:18px;
                border-radius:10px;
                border:0;
            }
        </style>
    </head>
    <body>
        <h2>AI SMART TV BOX</h2>

        <button class="big" onclick="run('/start_ai')">Start AI</button>
        <button class="big danger" onclick="run('/stop_ai')">Stop AI</button>

        <hr>

        <button class="media" onclick="run('/youtube')">YouTube</button>
        <button class="media" onclick="run('/netflix')">Netflix</button>
        <button class="media" onclick="run('/hotstar')">JioHotstar</button>

        <hr>

        <button onclick="run('/up')">Up</button><br>
        <button onclick="run('/left')">Left</button>
        <button onclick="run('/enter')">OK</button>
        <button onclick="run('/right')">Right</button><br>
        <button onclick="run('/down')">Down</button>

        <br><br>

        <button onclick="run('/back')">Back</button>
        <button onclick="run('/esc')">Exit</button>
        <button onclick="run('/fullscreen')">Full</button>

        <br><br>

        <button onclick="run('/volup')">Vol +</button>
        <button onclick="run('/voldown')">Vol -</button>
        <button onclick="run('/mute')">Mute</button>

        <br><br>

        <input id="search" placeholder="Type search text">
        <button class="big" onclick="sendText()">Send Text</button>

        <script>
            function run(url) {
                document.body.style.pointerEvents = "none";
                fetch(url);
                setTimeout(() => {
                    document.body.style.pointerEvents = "auto";
                }, 700);
            }

            function sendText() {
                let txt = document.getElementById("search").value;
                fetch('/type?text=' + encodeURIComponent(txt));
            }
        </script>
    </body>
    </html>
    """

@app.route("/start_ai")
def start_ai():
    stop_browser()
    stop_ai()
    time.sleep(1)
    run("cd /home/pi && python3 /home/pi/ai_ui_v3.py")
    return "AI started"

@app.route("/stop_ai")
def stop_ai_route():
    stop_ai()
    return "AI stopped"

@app.route("/youtube")
def youtube():
    stop_ai()
    stop_browser()
    time.sleep(1)
    run("chromium https://youtube.com")
    return "Opening YouTube"

@app.route("/netflix")
def netflix():
    stop_ai()
    stop_browser()
    time.sleep(1)
    run("chromium https://netflix.com")
    return "Opening Netflix"

@app.route("/hotstar")
def hotstar():
    stop_ai()
    stop_browser()
    time.sleep(1)
    run("chromium https://www.hotstar.com")
    return "Opening JioHotstar"

@app.route("/up")
def up():
    os.system("xdotool key Up")
    return "up"

@app.route("/down")
def down():
    os.system("xdotool key Down")
    return "down"

@app.route("/left")
def left():
    os.system("xdotool key Left")
    return "left"

@app.route("/right")
def right():
    os.system("xdotool key Right")
    return "right"

@app.route("/enter")
def enter():
    os.system("xdotool key Return")
    return "enter"

@app.route("/back")
def back():
    os.system("xdotool key BackSpace")
    return "back"

@app.route("/esc")
def esc():
    os.system("xdotool key Escape")
    return "escape"

@app.route("/fullscreen")
def fullscreen():
    os.system("xdotool key F11")
    return "fullscreen"

@app.route("/volup")
def volup():
    os.system("amixer set Master 5%+")
    return "volume up"

@app.route("/voldown")
def voldown():
    os.system("amixer set Master 5%-")
    return "volume down"

@app.route("/mute")
def mute():
    os.system("amixer set Master toggle")
    return "mute"

@app.route("/type")
def type_text():
    text = request.args.get("text", "")
    safe = text.replace('"', '').replace("'", "")
    os.system(f'xdotool type "{safe}"')
    return "typed"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
