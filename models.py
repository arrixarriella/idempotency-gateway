from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class PaymentRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    idempotency_key = db.Column(db.String(200), unique=True, nullable=False)
    request_body = db.Column(db.Text, nullable=False)
    response_body = db.Column(db.Text, nullable=False)
    status_code = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(50), nullable=False)