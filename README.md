# Idempotency-Gateway (Pay-Once Protocol)

## 🏗️ System Overview

The Idempotency-Gateway is a Flask-based backend service designed to prevent duplicate payment processing in distributed systems.

It ensures that each payment request is processed exactly once using an **Idempotency-Key**, even in cases of network retries or timeouts.

---

## 📌 Architecture Diagram

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Database

    Client->>API: POST /process-payment (Idempotency-Key + body)

    API->>Database: Check Idempotency-Key

    alt Key does NOT exist
        API->>API: Process payment (2s delay)
        API->>Database: Store request + response
        API-->>Client: 201 Created + response
    else Key exists + same body
        API-->>Client: Return cached response
        Note right of API: X-Cache-Hit: true
    else Key exists + different body
        API-->>Client: 409 Conflict error
    end