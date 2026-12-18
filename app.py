# Cloud Computing – Tutorial 3: one Flask app, two ways to run it
#   1. In a Docker container on your laptop   (docker build / docker run)
#   2. As a serverless function on Vercel      (git push → automatic deploy)
# The code is the same in both places. Only the environment around it changes.

import os
import platform
import socket
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template_string

# Vercel looks for a Flask object called "app" in app.py, so keep this name.
app = Flask(__name__)
app.json.sort_keys = False   # keep the JSON keys in the order we wrote them

#MESSAGE = "Hello from Cloud Computing Tutorial 3!"
MESSAGE = "Marija's first container!"


def where_am_i():
    """Work out where this code is running, from environment variables."""
    # Vercel sets VERCEL=1 (its functions also run on AWS Lambda underneath)
    if os.environ.get("VERCEL") or os.environ.get("AWS_LAMBDA_FUNCTION_NAME"):
        if os.environ.get("VERCEL_REGION") == "local":   # the local rehearsal (Step 7)
            return "Vercel-style test on your laptop"
        return "Vercel serverless function"
    if os.environ.get("APP_RUNTIME") == "docker":  # our Dockerfile sets this
        return "Docker container"
    return "Your computer (no container)"


def info():
    return {
        "message": MESSAGE,
        "running_in": where_am_i(),
        "hostname": socket.gethostname(),          # in Docker: the container ID
        "region": os.environ.get("VERCEL_REGION", "-"),  # e.g. fra1 = Frankfurt
        "python": platform.python_version(),
        "os": platform.system() + " " + platform.release(),
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
    }


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Tutorial 3 – Flask app</title>
  <style>
    body { font-family: system-ui, Arial, sans-serif; background: #f4f7fb; color: #1b2130; margin: 0; }
    main { max-width: 640px; margin: 48px auto; background: #fff; border-radius: 14px; padding: 28px 32px;
           box-shadow: 0 6px 24px rgba(0, 60, 116, .12); }
    h1 { color: #155888; margin-top: 0; }
    .badge { display: inline-block; background: #00a0ec; color: #fff; border-radius: 999px; padding: 4px 14px; font-weight: 600; }
    table { border-collapse: collapse; width: 100%; margin-top: 18px; }
    td { border-bottom: 1px solid #e3e8ef; padding: 8px 6px; }
    td:first-child { color: #5b6475; width: 38%; }
    code, td:last-child { font-family: Consolas, Menlo, monospace; }
    footer { margin-top: 20px; color: #5b6475; font-size: 14px; }
  </style>
</head>
<body>
  <main>
    <h1>{{ i.message }}</h1>
    <p>This page is running in: <span class="badge">{{ i.running_in }}</span></p>
    <table>
      <tr><td>Hostname</td><td>{{ i.hostname }}</td></tr>
      <tr><td>Region</td><td>{{ i.region }}</td></tr>
      <tr><td>Python version</td><td>{{ i.python }}</td></tr>
      <tr><td>Operating system</td><td>{{ i.os }}</td></tr>
      <tr><td>Server time (UTC)</td><td>{{ i.time_utc }}</td></tr>
    </table>
    <footer>The same data as JSON: <a href="/api/info"><code>/api/info</code></a></footer>
  </main>
</body>
</html>"""


@app.route("/")
def home():
    return render_template_string(PAGE, i=info())


@app.route("/api/info")
def api_info():
    return jsonify(info())


# Only used when you start the file yourself ("python app.py"), for example
# inside the Docker container. Vercel imports "app" and ignores this part.
if __name__ == "__main__":
    import signal
    import sys

    # Let "docker stop" end the app at once (without this it waits 10 seconds).
    signal.signal(signal.SIGTERM, lambda *args: sys.exit(0))
    # 0.0.0.0 = accept connections from outside the container, not only from inside it
    app.run(host="0.0.0.0", port=5000)
