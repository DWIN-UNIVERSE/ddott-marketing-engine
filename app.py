from flask import Flask, request, render_template
from dotenv import load_dotenv
import os
import requests

load_dotenv()

app = Flask(__name__)

WORKER_URL = os.getenv("WORKER_URL", "").rstrip("/")
APP_TOKEN = os.getenv("APP_TOKEN", "")

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():

    audience = request.form.get("audience", "Viewers")
    content_type = request.form.get(
        "content_type", "Social media promotional post"
    )
    language = request.form.get("language", "English")
    instructions = request.form.get("instructions", "")[:3000]

    allowed_audiences = ["Viewers", "Creators", "Advertisers"]
    if audience not in allowed_audiences:
        return render_template(
            "index.html", result="Invalid audience selection."
        )

    if not WORKER_URL or not APP_TOKEN:
        return render_template(
            "index.html",
            result="Configuration missing. Check your private .env file."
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
            result = (
                f"Provider: {data.get('provider', 'AI')} | "
                f"Model: {data.get('model', '')}\n\n{result}"
            )

    except requests.exceptions.Timeout:
        result = "Request timed out. Please try again."

    except requests.exceptions.RequestException as e:
        result = f"Connection error: {str(e)}"

    except Exception as e:
        result = f"Unexpected error: {str(e)}"

    return render_template("index.html", result=result)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
