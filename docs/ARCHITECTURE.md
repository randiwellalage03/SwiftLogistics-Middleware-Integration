# Architecture and integration workflow

This document describes the implementation in the academic SwiftLogistics Middleware Integration prototype, rather than a proposed production deployment.

## Component responsibilities

| Component | Responsibility |
| --- | --- |
| SwiftTrack client | Submits orders via HTTP and subscribes to status updates by WebSocket. |
| FastAPI order router | Validates input, generates a UUID and schedules a background task. |
| Order orchestrator | Sequentially calls CMS, ROS and WMS adapters and publishes status events. |
| CMS adapter | Simulates a SOAP-based legacy client management system. |
| ROS adapter | Simulates a REST-based route optimisation service. |
| WMS adapter | Simulates a TCP-based warehouse management service. |
| RabbitMQ publisher | Sends JSON status events to a durable queue with persistent message properties. |
| RabbitMQ consumer | Consumes and acknowledges events in a separate thread, updates in-memory state and schedules WebSocket notifications on the application event loop. |
| Metrics router | Reports the queue's current message count. |
| In-memory state | Stores order status and details during the running application process. |

## Order workflow

```mermaid
sequenceDiagram
    participant C as SwiftTrack client
    participant A as FastAPI
    participant O as Orchestrator
    participant S as Simulated adapters
    participant Q as RabbitMQ
    participant W as Consumer / WebSocket
    C->>A: POST /api/orders
    A-->>C: Order ID and accepted response
    A->>O: Schedule background processing
    C->>W: Subscribe with order ID
    O->>S: CMS (SOAP simulation)
    O->>Q: CMS_PROCESSED
    O->>S: ROS (REST simulation)
    O->>Q: ROUTE_PLANNED
    O->>S: WMS (TCP simulation)
    O->>Q: WMS_NOTIFIED
    O->>Q: READY_FOR_DELIVERY
    Q-->>W: Deliver individual status events
    W-->>C: Notify connected client
```

This sequence illustrates the success path. RabbitMQ consumption can occur concurrently as individual events arrive; notifications sent before the client subscribes are not replayed.

## Status lifecycle

```mermaid
flowchart TD
    R[RECEIVED] --> C[CMS_PROCESSED]
    C --> P[ROUTE_PLANNED]
    P --> W[WMS_NOTIFIED]
    W --> D[READY_FOR_DELIVERY]
    R -. Error .-> F[FAILED]
    C -. Error .-> F
    P -. Error .-> F
    W -. Error .-> F
```

The orchestrator initializes RECEIVED locally. Subsequent statuses are published to the message broker. On an exception, it attempts to update local state and publish a FAILED event.

## Architectural patterns

- **Adapter pattern:** integration-specific simulations sit behind separate Python functions.
- **Orchestration:** a central workflow coordinates the three calls in a defined sequence.
- **Message-oriented middleware:** RabbitMQ separates status publishers from the status consumer.
- **Asynchronous processing:** FastAPI background tasks and a dedicated consumer thread keep the order acceptance path separate from the simulated integration workflow.
- **Event notification:** status events are forwarded to connected clients over WebSocket.

## Prototype scope and future work

The implementation demonstrates these patterns with local services and simulated integrations. RabbitMQ transports status updates, not the original order-processing job, so the current design does not guarantee recovery of unfinished orders after a restart. Durable queues alone do not guarantee delivery or end-to-end processing.

Potential improvements include a persistent order store, reliable job queue, publisher confirms, reconnection and retry policies, dead-letter handling, idempotency, authenticated endpoints and WebSocket sessions, and automated integration tests. The status endpoint needs a missing state import in `app/main.py` (from `app.state import order_statuses`).

These are documented follow-up opportunities, not changes made to the original assignment code.
