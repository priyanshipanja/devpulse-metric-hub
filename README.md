# DevPulse – Real-Time Service Health & Developer Velocity Hub

![Python](https://img.shields.io/badge/Backend-Python%203-3776AB?style=flat-square&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite%203-003B57?style=flat-square&logo=sqlite&logoColor=white)
![JavaScript](https://img.shields.io/badge/Frontend-ES6%20Vanilla%20JS-F7DF1E?style=flat-square&logo=javascript&logoColor=black)
![CSS3](https://img.shields.io/badge/Design-Cyberpunk%20Dark%20Theme-1572B6?style=flat-square&logo=css3&logoColor=white)
![Architecture](https://img.shields.io/badge/Architecture-Full--Stack%20Zero--Dependency-success?style=flat-square)

DevPulse is a full-stack developer telemetry and cluster observability platform. It monitors microservice operational health, API response latencies, SLA uptime targets, and continuous integration/deployment activity streams in real-time.

Built with **Zero External Dependencies** — leveraging Python's standard library (`http.server`, `sqlite3`, `json`) on the backend and modern vanilla ES6+ with native CSS custom properties on the frontend.

---

## 🌟 Key Features

- **Real-Time Telemetry Dashboard:**
  - Live throughput meters tracking CPU load, memory working sets, requests per second (RPS), and error margins with 2-second polling intervals.
- **Microservices Inventory & Health Registry:**
  - Track services across security, billing, machine learning, and edge caching domains.
  - Interactive registration modal allowing developers to register new microservices and benchmark latency SLAs.
- **Continuous Deployment & Activity Feed:**
  - Chronological timeline tracking commits, canary rollouts, region deployments, and incident alerts with visual status tags.
  - Interactive event simulation trigger for testing live pipeline alerts.
- **RESTful Backend API:**
  - Endpoints for aggregated overview metrics (`/api/overview`), service registries (`/api/services`), streaming event history (`/api/activities`), and real-time node stats (`/api/metrics/realtime`).
- **Persistent Local Database:**
  - Embedded SQLite database (`devpulse.db`) with automatic schema initialization and relational foreign-key integrity.

---

## 🏗️ System Architecture

```
devpulse-metric-hub/
├── server/
│   └── server.py         # Pure Python HTTP/REST API server & SQLite persistence
├── client/
│   ├── css/
│   │   └── style.css     # Dark-mode dashboard typography and responsive grid
│   ├── js/
│   │   └── app.js        # Dynamic DOM controller and telemetry polling loop
│   └── index.html        # Main dashboard interface and modal dialogs
├── .gitignore            # Clean git tracking rules
└── README.md             # Platform documentation
```

---

## ⚡ Quickstart Guide

### 1. Prerequisites
- Python 3.8+ installed on your system.
- No `pip install` or external packages required!

### 2. Clone the Repository
```bash
git clone https://github.com/priyanshipanja/devpulse-metric-hub.git
cd devpulse-metric-hub
```

### 3. Launch the Platform
Run the native server:
```bash
python server/server.py
```

### 4. Access the Dashboard
Open your browser and navigate to:
```
http://localhost:5050
```

---

## 📡 REST API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/overview` | Returns cluster uptime, health percentage, and average latency |
| `GET` | `/api/services` | Fetches all registered microservices and their statuses |
| `POST` | `/api/services` | Registers a new microservice with latency and uptime targets |
| `GET` | `/api/activities` | Returns the recent stream of deployment and commit events |
| `POST` | `/api/activities` | Publishes a new pipeline or deployment event to the timeline |
| `GET` | `/api/metrics/realtime` | Streams live CPU, memory, RPS, and error rate telemetry |

---

## 📜 License

MIT License © [Priyanshi Panja](https://github.com/priyanshipanja)
