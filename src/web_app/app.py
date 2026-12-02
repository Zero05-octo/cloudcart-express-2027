"""
CloudCart Express — Full-Stack Logistics & Shipment Tracking Portal
Backend: Python Flask + Gunicorn
Database: Amazon DynamoDB (cloudcart-shipments) with automatic local fallback
"""

import os
import time
import uuid
import socket
from datetime import datetime
from flask import Flask, render_template, request, jsonify
import boto3

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
DYNAMODB_TABLE = os.getenv("DYNAMODB_TABLE", "cloudcart-shipments")
HOSTNAME = socket.gethostname()
START_TIME = time.time()

dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)

LOCAL_SHIPMENTS = [
    {
        "tracking_id": "CC-SHIP-1001",
        "sender_name": "PT Nusantara Tech",
        "destination": "Surabaya, ID",
        "weight_kg": "4.5",
        "shipping_tier": "EXPRESS_AIR",
        "status": "IN_TRANSIT",
        "created_at": "2026-12-01 09:30:00"
    },
    {
        "tracking_id": "CC-SHIP-1002",
        "sender_name": "Global Electronics",
        "destination": "Singapore, SG",
        "weight_kg": "12.0",
        "shipping_tier": "PRIORITY_FREIGHT",
        "status": "DELIVERED",
        "created_at": "2026-12-01 11:15:00"
    }
]

@app.route("/")
def index():
    return render_template(
        "index.html",
        version=APP_VERSION,
        hostname=HOSTNAME,
        table_name=DYNAMODB_TABLE,
        region=AWS_REGION
    )

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "CloudCart-Express-Portal",
        "version": APP_VERSION,
        "hostname": HOSTNAME,
        "dynamodb_table": DYNAMODB_TABLE,
        "uptime_seconds": round(time.time() - START_TIME, 2)
    }), 200

@app.route("/api/shipments", methods=["GET", "POST"])
def handle_shipments():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        sender = str(data.get("sender_name", "")).strip()
        dest = str(data.get("destination", "")).strip()
        weight = data.get("weight_kg", 1.0)
        tier = str(data.get("shipping_tier", "STANDARD"))

        if not sender or not dest:
            return jsonify({"status": "error", "message": "sender_name and destination are required"}), 400

        tracking_id = f"CC-SHIP-{uuid.uuid4().hex[:6].upper()}"
        created_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        item = {
            "tracking_id": tracking_id,
            "sender_name": sender,
            "destination": dest,
            "weight_kg": str(weight),
            "shipping_tier": tier,
            "status": "DISPATCHED",
            "created_at": created_at
        }

        db_source = "Local Memory"
        try:
            table = dynamodb.Table(DYNAMODB_TABLE)
            table.put_item(Item=item)
            db_source = "Amazon DynamoDB"
        except Exception:
            pass

        LOCAL_SHIPMENTS.insert(0, item)
        return jsonify({
            "status": "success",
            "database_source": db_source,
            "shipment": item
        }), 201

    # GET
    try:
        table = dynamodb.Table(DYNAMODB_TABLE)
        resp = table.scan(Limit=20)
        items = resp.get("Items", [])
        if items:
            return jsonify({"status": "success", "database_source": "Amazon DynamoDB", "shipments": items}), 200
    except Exception:
        pass

    return jsonify({"status": "success", "database_source": "Local Memory", "shipments": LOCAL_SHIPMENTS[:20]}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 8080)), debug=False)
