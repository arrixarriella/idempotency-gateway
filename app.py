from flask import Flask, request, jsonify
import json
import time

from config import Config
from models import db, PaymentRequest
from threading import Lock

processing_lock = Lock()

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

with app.app_context():
    db.create_all()


@app.route("/process-payment", methods=["POST"])
def process_payment():
    idempotency_key = request.headers.get("Idempotency-Key")

    if not idempotency_key:
        return jsonify({"error": "Missing Idempotency-Key"}), 400

    body = request.get_json()
    body_str = json.dumps(body, sort_keys=True)

    with processing_lock:
        existing = PaymentRequest.query.filter_by(
            idempotency_key=idempotency_key
        ).first()

        if existing:
            if existing.request_body == body_str:
                response = jsonify(json.loads(existing.response_body))
                response.status_code = existing.status_code
                response.headers["X-Cache-Hit"] = "true"
                return response

            return jsonify({
                "error": "Idempotency key already used for a different request body."
            }), 409

        time.sleep(2)

        amount = body.get("amount")
        currency = body.get("currency")

        response_data = {
            "message": f"Charged {amount} {currency}"
        }

        record = PaymentRequest(
            idempotency_key=idempotency_key,
            request_body=body_str,
            response_body=json.dumps(response_data),
            status_code=201,
            status="success"
        )

        db.session.add(record)
        db.session.commit()

        return jsonify(response_data), 201
    # CASE 2: New request (simulate processing)
    time.sleep(2)

    amount = body.get("amount")
    currency = body.get("currency")

    response_data = {
        "message": f"Charged {amount} {currency}"
    }

    # Save to DB
    record = PaymentRequest(
        idempotency_key=idempotency_key,
        request_body=body_str,
        response_body=json.dumps(response_data),
        status_code=201,
        status="success"
    )

    db.session.add(record)
    db.session.commit()

    return jsonify(response_data), 201


if __name__ == "__main__":
    app.run(debug=True)