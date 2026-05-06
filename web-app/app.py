import os
from pathlib import Path
from dotenv import load_dotenv
import traceback
import subprocess

from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
from google.auth.transport.requests import Request
from google.oauth2 import id_token

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(dotenv_path=BASE_DIR.parent / ".env")
CLOUD_RUN_URL = os.getenv("CLOUD_RUN_URL")

app = Flask(__name__)
CORS(app)

@app.route("/hello")
def hello():
    return jsonify({"message": "Hello, World!"})

@app.route("/call", methods=["POST"])
def call_cloud_run():
    try:
        send_data = request.get_json()
        
        # サーバ側でトークン取得
        # token = id_token.fetch_id_token(Request(), CLOUD_RUN_URL)

        # headers = {
        #     "Authorization": f"Bearer {token}"
        # }

        res = requests.post(
            url=CLOUD_RUN_URL,
            json=[send_data],
            # headers=headers
        )

        return jsonify({
            "status": res.status_code,
            "body": res.text
        })

    except Exception as e:
        traceback.print_exc()
        print(f"Error: {e}")
        return jsonify({
            "error": str(e)
        }), 500

if __name__ == "__main__":
    app.run(debug=True)