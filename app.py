
from flask import Flask, request, render_template_string
from dotenv import load_dotenv
import os
import requests

load_dotenv()

app = Flask(__name__)

WORKER_URL = os.getenv("WORKER_URL", "").rstrip("/")
APP_TOKEN = os.getenv("APP_TOKEN", "")

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ddott.TV Marketing Engine</title>
<style>
body {
    margin: 0;
    padding: 20px;
    background: #101522;
    color: white;
    font-family: Arial, sans-serif;
}
h1 { color: #42dca0; }
.card {
    background: #1d293b;
    padding: 18px;
    border-radius: 14px;
    margin: 14px 0;
}
button {
    background: #42dca0;
    color: #101522;
    border: 0;
    padding: 13px;
    border-radius: 9px;
    font-weight: bold;
    width: 100%;
}
select, textarea {
    width: 100%;
    padding: 12px;
    margin: 10px 0;
    box-sizing: border-box;
    border-radius: 8px;
}
textarea { min-height: 110px; }
.result {
    white-space: pre-wrap;
    line-height: 1.5;
    overflow-wrap: anywhere;
}
</style>
</head>
<body>

<h1>🌍 Ddott.TV</h1>
<p>Marketing Engine | Watch. Earn. Own.</p>

<div class="card">
<h3>📢 Campaign Manager</h3>
<p>Three audiences. One ecosystem.</p>
<p>👀 Viewers</p>
<p>🎬 Creators</p>
<p>📣 Advertisers</p>
</div>

<div class="card">
<h3>🧠 AI Promotion Studio</h3>

<form method="POST" action="/generate">

<label>Choose audience</label>
<select name="audience">
<option value="Viewers">Viewers</option>
<option value="Creators">Creators</option>
<option value="Advertisers">Advertisers</option>
</select>

<label>Content type</label>
<select name="content_type">
<option value="Social media promotional post">Social media post</option>
<option value="Video advertisement script">Video script</option>
<option value="Marketing campaign">Marketing campaign</option>
<option value="Short promotional caption">Short caption</option>
</select>

<label>Language</label>
<select name="language">
<option>English</option>
<option>Malayalam</option>
<option>English and Malayalam</option>
</select>

<label>Additional instructions</label>
<textarea name="instructions"
placeholder="Describe your promotion idea..."></textarea>

<button type="submit">Generate with AI</button>
</form>
</div>

{% if result %}
<div class="card">
<h3>✨ AI Generated Content</h3>
<div class="result">{{ result }}</div>
</div>
{% endif %}

<div class="card">
<h3>🚀 Ddott.TV</h3>
<a href="https://ddott.live" target="_blank"
style="color:#42dca0">Visit Official Platform</a>
</div>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/generate", methods=["POST"])
def generate():
    audience = request.form.get("audience", "Viewers")
    content_type = request.form.get(
        "content_type", "Social media post"
    )
    language = request.form.get("language", "English")
    instructions = request.form.get("instructions", "")[:3000]

    if not WORKER_URL or not APP_TOKEN:
        return render_template_string(
            HTML,
            result="Configuration missing. Check your .env file."
        )

    payload = {
        "audience": audience,
        "format": content_type,
        "language": language,
        "instructions": instructions
    }

    try:
        response = requests.post(
            WORKER_URL + "/generate",
            headers={
                "Authorization": f"Bearer {APP_TOKEN}",
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=90
        )

        try:
            data = response.json()
        except ValueError:
            data = {}

        if response.status_code != 200:
            error = data.get("error", "Worker request failed")
            details = data.get("details", "")
            result = f"{error}: {details}" if details else error
        else:
            result = data.get("content", "No content returned.")

            provider = data.get("provider", "AI")
            model = data.get("model", "")

            result = (
                f"Provider: {provider} | Model: {model}\n\n"
                f"{result}"
            )

    except requests.exceptions.Timeout:
        result = "Request timed out. Please try again."

    except requests.exceptions.RequestException as e:
        result = f"Connection error: {str(e)}"

    except Exception as e:
        result = f"Unexpected error: {str(e)}"

    return render_template_string(HTML, result=result)


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )

