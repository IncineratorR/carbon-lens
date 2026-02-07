"""
CarbonLens - AI Carbon Footprint Calculator
Estimates carbon emissions from AI model training, inference, cloud usage, and daily activities.
"""

from flask import Flask, render_template, request, jsonify
from utils.carbon_calculator import CarbonCalculator
from utils.ai_emissions import AIEmissionsEstimator

app = Flask(__name__)
calculator = CarbonCalculator()
ai_estimator = AIEmissionsEstimator()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/ai-emissions", methods=["POST"])
def estimate_ai():
    data = request.get_json()
    model = data.get("model", "")
    task = data.get("task", "inference")
    hours = data.get("hours", 1)
    gpu_count = data.get("gpu_count", 1)
    result = ai_estimator.estimate(model, task, hours, gpu_count)
    return jsonify(result)


@app.route("/api/cloud-emissions", methods=["POST"])
def estimate_cloud():
    data = request.get_json()
    provider = data.get("provider", "aws")
    region = data.get("region", "us-east-1")
    instance_type = data.get("instance_type", "")
    hours = data.get("hours", 1)
    result = calculator.cloud_emissions(provider, region, instance_type, hours)
    return jsonify(result)


@app.route("/api/lifestyle", methods=["POST"])
def lifestyle_footprint():
    data = request.get_json()
    result = calculator.lifestyle_footprint(data)
    return jsonify(result)


@app.route("/api/compare-models", methods=["POST"])
def compare():
    data = request.get_json()
    models = data.get("models", [])
    result = ai_estimator.compare_models(models)
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=5008)
