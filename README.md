# SwiftLogistics Middleware Integration

An academic middleware prototype that demonstrates how heterogeneous logistics systems can be coordinated through a Python-based, event-driven architecture.

**Academic context:** University of Colombo School of Computing (UCSC) · SCS2314 · Assignment 4 · Group project

## Overview

SwiftLogistics is a logistics case study involving three independent systems: a Client Management System (CMS), Route Optimisation System (ROS), and Warehouse Management System (WMS). The prototype demonstrates a unified order submission workflow and real-time delivery status notifications through a simple SwiftTrack client portal.

## Features

- REST API for order submission with Pydantic request validation and generated order IDs.
- Asynchronous order orchestration through three simulated system adapters: SOAP (CMS), REST (ROS), and TCP (WMS).
- RabbitMQ queue for order-status events, using durable queue declarations and persistent messages.
- WebSocket notifications for live updates to the client portal.
- In-memory status storage and a queue metrics endpoint.
- Simulated integration delays and failures to demonstrate success and failure paths.
- Interactive API documentation through FastAPI Swagger UI.

The external systems are simulated by Python functions; this is not a production integration with live SOAP, REST or TCP services.

## System architecture

```mermaid
flowchart LR
    UI["SwiftTrack client portal"]
    API["FastAPI REST API"]
    ORC["Background order orchestrator"]
    CMS["CMS adapter\nSOAP simulation"]
    ROS["ROS adapter\nREST simulation"]
    WMS["WMS adapter\nTCP simulation"]
    MQ[("RabbitMQ status queue")]
    CON["Consumer thread"]
    STATE[("In-memory order state")]
    WS["WebSocket endpoint"]
    UI -->|Submit order| API
    API --> ORC
    ORC --> CMS
    ORC --> ROS
    ORC --> WMS
    ORC -->|Publish status events| MQ
    ORC --> STATE
    MQ --> CON
    CON --> STATE
    CON --> WS
    WS -->|Live notifications| UI
```

For a more detailed explanation of the workflow, design decisions and current limitations, see [Architecture documentation](docs/ARCHITECTURE.md).

## Technology stack

| Technology | Purpose |
| --- | --- |
| Python 3.11 | Application runtime |
| FastAPI / Uvicorn | REST API, WebSocket server and application hosting |
| Pydantic | Data models and request validation |
| RabbitMQ / Pika | Asynchronous status-event messaging |
| Docker Compose | Local RabbitMQ service |
| HTML, JavaScript, Bootstrap | Browser-based demonstration client |

## Project structure

```text
.
├── app/
│   ├── adapters/          # Simulated CMS, ROS and WMS adapters
│   ├── messaging/         # RabbitMQ publisher and consumer
│   ├── mocks/             # Placeholder modules
│   ├── routers/           # Order and queue metrics endpoints
│   ├── services/          # Order orchestration
│   ├── websocket/         # Client notification handling
│   ├── config.py          # Environment configuration
│   ├── main.py            # FastAPI entry point
│   ├── models.py          # Pydantic models
│   └── state.py           # In-memory order statuses
├── static/
│   └── index.html         # SwiftTrack demo portal
├── docs/
│   └── ARCHITECTURE.md
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Local setup

### Prerequisites

- Python 3.11 (the runtime indicated by the original project environment)
- Docker Desktop with Docker Compose
- Git (if cloning the repository)

Run these commands in Windows Command Prompt, from the repository root (the folder containing `app/`, `static/` and `requirements.txt`).

### 1. Clone the repository (optional if already downloaded)

```cmd
git clone https://github.com/randiwellalage03/SwiftLogistics-Middleware-Integration.git
cd SwiftLogistics-Middleware-Integration
```

### 2. Set up the Python environment

```cmd
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

### 3. Start RabbitMQ

Ensure Docker Desktop is running, then execute:

```cmd
docker compose up -d
docker compose ps
```

Wait until RabbitMQ is ready. The application defaults to a local broker and the `order_processing` queue. If custom configuration is needed, set `RABBITMQ_URL` and `QUEUE_NAME` in a private local `.env` file. Do not commit that file. The bundled broker configuration uses default local development credentials and is not suitable for public deployment.

### 4. Start the application

From the repository root (do not change into the `app` directory):

```cmd
python -m uvicorn app.main:app --reload --port 8000
```

| Service | Local URL |
| --- | --- |
| SwiftTrack demo portal | http://localhost:8000/static/index.html |
| Interactive API docs | http://localhost:8000/docs |
| RabbitMQ management | http://localhost:15672 |
| Queue metrics | http://localhost:8000/api/queue_stats |

### 5. Try the demo

1. Open the SwiftTrack demo portal.
2. Enter example item names and a fictional delivery address.
3. Select **Submit Order** and copy the returned order ID.
4. Select **Connect to Updates** promptly to receive subsequent WebSocket events.
5. Check queue metrics in the API documentation or the RabbitMQ dashboard.

The simulated adapters can intentionally fail, so a failed order may be an expected demonstration outcome. WebSocket updates sent before a connection is opened are not replayed.

To stop the application press Ctrl+C, then run `docker compose down` from the project root.

## API reference

| Method / protocol | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/api/orders` | Submit an order for background processing |
| GET | `/api/queue_stats` | Inspect the RabbitMQ queue message count |
| GET | `/status/{order_id}` | Retrieve current order status (known issue below) |
| WebSocket | `/ws/status/{order_id}` | Receive real-time order status events |

Example request body for `POST /api/orders`:

```json
{
  "items": ["Laptop", "Charger"],
  "addresses": [
    {
      "street": "Example Street",
      "city": "Colombo",
      "postal_code": "00100"
    }
  ]
}
```

## Current limitations

This is the original academic prototype, not a production-ready service.

- The original `app/main.py` status endpoint references `order_statuses` without importing it. It may return a server error until that import is added.
- Order state is in memory and is lost on restart.
- External integrations are simulations; stand-alone mock modules are placeholders.
- WebSocket updates are live-only and the demo client points to localhost.
- Authentication, authorization, production secret management and robust retry/recovery are not implemented.
- Local setup instructions were checked against the source code; the application has not been independently run or integration-tested for this documentation update.

## Academic credits

Developed collaboratively as a university group assignment for UCSC (SCS2314, Assignment 4). This repository is a personal portfolio copy of the group's work, not a claim of sole authorship. Credit belongs to all original group members.

The original assignment source has been retained; this portfolio documentation describes its implementation and limitations.
