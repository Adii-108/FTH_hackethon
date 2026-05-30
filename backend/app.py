from flask import Flask, request, jsonify
from flask_cors import CORS
from scraper import enrich_company

import json
import os

app = Flask(__name__)
CORS(app)

RESULTS_FILE = "results.json"


# Home Route
@app.route("/")
def home():
    return "Backend Running"


# POST /enrich
@app.route("/enrich", methods=["POST"])
def enrich():

    data = request.get_json()

    if not data or "url" not in data:
        return jsonify({
            "error": "URL is required"
        }), 400

    url = data["url"]

    try:
        result = enrich_company(url)

        all_results = []

        if os.path.exists(RESULTS_FILE):
            with open(RESULTS_FILE, "r") as f:
                try:
                    all_results = json.load(f)
                except:
                    all_results = []

        all_results.append(result)

        with open(RESULTS_FILE, "w") as f:
            json.dump(all_results, f, indent=4)

        return jsonify(result)

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500


# GET /results
@app.route("/results", methods=["GET"])
def results():

    if not os.path.exists(RESULTS_FILE):
        return jsonify([])

    with open(RESULTS_FILE, "r") as f:
        data = json.load(f)

    return jsonify(data)


if __name__ == "__main__":
    app.run(debug=True)