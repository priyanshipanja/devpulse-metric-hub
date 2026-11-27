"""
DevPulse - Real-Time Developer Activity & Service Health Intelligence Hub
Backend Server - Pure Python 3 Standard Library (http.server, sqlite3, json, urllib)
Zero external dependencies required.
"""

import http.server
import json
import os
import re
import sqlite3
import sys
import time
import urllib.parse
from datetime import datetime, timezone

PORT = 5050
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
CLIENT_DIR = os.path.join(PROJECT_DIR, "client")
DB_FILE = os.path.join(PROJECT_DIR, "devpulse.db")


def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    # Services / Repositories table
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            category TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'operational', -- 'operational', 'degraded', 'outage'
            latency_ms INTEGER NOT NULL DEFAULT 45,
            uptime_pct REAL NOT NULL DEFAULT 99.9,
            last_checked TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """
    )

    # Commits & Deployments Activity Log
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service_id INTEGER NOT NULL,
            type TEXT NOT NULL, -- 'commit', 'deploy', 'alert', 'incident'
            author TEXT NOT NULL,
            message TEXT NOT NULL,
            branch TEXT DEFAULT 'main',
            status TEXT DEFAULT 'success',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (service_id) REFERENCES services(id) ON DELETE CASCADE
        )
    """
    )

    # Developer Velocity / Workload Metrics
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            cpu_usage REAL NOT NULL,
            memory_usage REAL NOT NULL,
            requests_per_sec INTEGER NOT NULL,
            error_rate REAL NOT NULL
        )
    """
    )

    # Pre-seed initial services if empty
    c.execute("SELECT COUNT(*) FROM services")
    if c.fetchone()[0] == 0:
        initial_services = [
            ("Core Auth Gateway", "Security", "operational", 24, 99.98),
            ("Payment Webhook Dispatcher", "Finance", "operational", 88, 99.95),
            ("Recommendation ML Pipeline", "AI / Data", "operational", 142, 99.70),
            ("Realtime Telemetry Ingestion", "Analytics", "degraded", 210, 98.40),
            ("Notification Edge Broker", "Infrastructure", "operational", 32, 99.99),
            ("Global CDN Cache Router", "Edge", "operational", 18, 100.0),
        ]
        c.executemany(
            """
            INSERT INTO services (name, category, status, latency_ms, uptime_pct)
            VALUES (?, ?, ?, ?, ?)
        """,
            initial_services,
        )

        initial_activities = [
            (
                1,
                "deploy",
                "Priyanshi Panja",
                "Deployed OAuth2 PKCE security patch v2.4.1",
                "main",
                "success",
            ),
            (
                3,
                "commit",
                "Priyanshi Panja",
                "Optimized vector search indexing throughput by 35%",
                "feature/ann-index",
                "success",
            ),
            (
                2,
                "commit",
                "Alex Rivera",
                "Implemented idempotent retry logic for Stripe webhooks",
                "main",
                "success",
            ),
            (
                4,
                "alert",
                "SRE Bot",
                "High ingestion queue latency spike observed (p99 > 210ms)",
                "main",
                "warning",
            ),
            (
                5,
                "deploy",
                "DevOps Automation",
                "Canary rollout to us-east-1 region complete",
                "release/1.8",
                "success",
            ),
            (
                1,
                "commit",
                "Priyanshi Panja",
                "Add rate-limiting token bucket middleware",
                "main",
                "success",
            ),
        ]
        c.executemany(
            """
            INSERT INTO activities (service_id, type, author, message, branch, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            initial_activities,
        )

    conn.commit()
    conn.close()


class DevPulseHandler(http.server.BaseHTTPRequestHandler):
    def end_headers(self):
        # Enable CORS for local dev flexibilities
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        # API Routes
        if path.startswith("/api/"):
            self.handle_api_get(path, query)
            return

        # Static Client Asset Delivery
        if path == "/" or path == "":
            file_path = os.path.join(CLIENT_DIR, "index.html")
        else:
            safe_path = path.lstrip("/")
            file_path = os.path.join(CLIENT_DIR, safe_path)

        if os.path.exists(file_path) and os.path.isfile(file_path):
            self.serve_file(file_path)
        else:
            self.send_error(404, "File Not Found")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/"):
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode("utf-8") if content_length > 0 else "{}"
            try:
                data = json.loads(body)
            except Exception:
                data = {}
            self.handle_api_post(path, data)
        else:
            self.send_error(405, "Method Not Allowed")

    def serve_file(self, file_path):
        content_type = "text/plain"
        if file_path.endswith(".html"):
            content_type = "text/html; charset=utf-8"
        elif file_path.endswith(".css"):
            content_type = "text/css; charset=utf-8"
        elif file_path.endswith(".js"):
            content_type = "application/javascript; charset=utf-8"
        elif file_path.endswith(".json"):
            content_type = "application/json; charset=utf-8"
        elif file_path.endswith(".svg"):
            content_type = "image/svg+xml"

        try:
            with open(file_path, "rb") as f:
                content = f.read()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        except Exception as e:
            self.send_error(500, f"Error reading file: {e}")

    def send_json(self, data, status_code=200):
        res = json.dumps(data).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(res)))
        self.end_headers()
        self.wfile.write(res)

    def handle_api_get(self, path, query):
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()

        if path == "/api/overview":
            # Aggregate dashboard statistics
            c.execute("SELECT COUNT(*) FROM services")
            total_services = c.fetchone()[0]

            c.execute("SELECT COUNT(*) FROM services WHERE status = 'operational'")
            healthy_services = c.fetchone()[0]

            c.execute("SELECT AVG(latency_ms) FROM services")
            avg_latency = round(c.fetchone()[0] or 0, 1)

            c.execute("SELECT AVG(uptime_pct) FROM services")
            avg_uptime = round(c.fetchone()[0] or 0, 2)

            c.execute("SELECT COUNT(*) FROM activities WHERE type = 'deploy'")
            total_deploys = c.fetchone()[0]

            data = {
                "total_services": total_services,
                "healthy_services": healthy_services,
                "system_health_pct": round((healthy_services / total_services * 100), 1) if total_services > 0 else 100,
                "avg_latency_ms": avg_latency,
                "avg_uptime_pct": avg_uptime,
                "total_deploys": total_deploys,
                "server_time": datetime.now(timezone.utc).isoformat(),
            }
            conn.close()
            self.send_json(data)
            return

        elif path == "/api/services":
            c.execute("SELECT * FROM services ORDER BY id ASC")
            services = [dict(r) for r in c.fetchall()]
            conn.close()
            self.send_json({"services": services})
            return

        elif path == "/api/activities":
            limit = int(query.get("limit", [20])[0])
            c.execute(
                """
                SELECT a.*, s.name as service_name
                FROM activities a
                JOIN services s ON a.service_id = s.id
                ORDER BY a.created_at DESC LIMIT ?
            """,
                (limit,),
            )
            activities = [dict(r) for r in c.fetchall()]
            conn.close()
            self.send_json({"activities": activities})
            return

        elif path == "/api/metrics/realtime":
            # Generate instant server health metrics
            import random

            cpu = round(random.uniform(18.0, 42.5), 1)
            mem = round(random.uniform(52.0, 68.0), 1)
            rps = random.randint(1240, 1890)
            err_rate = round(random.uniform(0.01, 0.15), 2)

            conn.close()
            self.send_json(
                {
                    "cpu_usage": cpu,
                    "memory_usage": mem,
                    "requests_per_sec": rps,
                    "error_rate": err_rate,
                    "timestamp": datetime.now(timezone.utc).strftime("%H:%M:%S"),
                }
            )
            return

        conn.close()
        self.send_json({"error": "Endpoint not found"}, status_code=404)

    def handle_api_post(self, path, data):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()

        if path == "/api/services":
            name = data.get("name", "").strip()
            category = data.get("category", "General").strip()
            status = data.get("status", "operational").strip()
            latency = int(data.get("latency_ms", 50))
            uptime = float(data.get("uptime_pct", 99.9))

            if not name:
                conn.close()
                self.send_json({"error": "Service name is required"}, status_code=400)
                return

            try:
                c.execute(
                    """
                    INSERT INTO services (name, category, status, latency_ms, uptime_pct)
                    VALUES (?, ?, ?, ?, ?)
                """,
                    (name, category, status, latency, uptime),
                )
                conn.commit()
                service_id = c.lastrowid

                # Auto-log creation event
                c.execute(
                    """
                    INSERT INTO activities (service_id, type, author, message, branch, status)
                    VALUES (?, 'deploy', 'Priyanshi Panja', ?, 'main', 'success')
                """,
                    (service_id, f"Registered new microservice: {name}"),
                )
                conn.commit()
                conn.close()
                self.send_json({"success": True, "id": service_id}, status_code=201)
            except sqlite3.IntegrityError:
                conn.close()
                self.send_json({"error": "Service with this name already exists"}, status_code=409)
            return

        elif path == "/api/activities":
            service_id = data.get("service_id")
            act_type = data.get("type", "commit")
            author = data.get("author", "Priyanshi Panja")
            message = data.get("message", "").strip()
            branch = data.get("branch", "main")
            status = data.get("status", "success")

            if not service_id or not message:
                conn.close()
                self.send_json({"error": "service_id and message are required"}, status_code=400)
                return

            c.execute(
                """
                INSERT INTO activities (service_id, type, author, message, branch, status)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
                (service_id, act_type, author, message, branch, status),
            )
            conn.commit()
            act_id = c.lastrowid
            conn.close()
            self.send_json({"success": True, "id": act_id}, status_code=201)
            return

        conn.close()
        self.send_json({"error": "Endpoint not found"}, status_code=404)


if __name__ == "__main__":
    init_db()
    server_address = ("", PORT)
    httpd = http.server.HTTPServer(server_address, DevPulseHandler)
    print(f"============================================================")
    print(f"⚡ DevPulse Intelligence Hub is running at http://localhost:{PORT}")
    print(f"Serving Client from: {CLIENT_DIR}")
    print(f"Database: {DB_FILE}")
    print(f"Press Ctrl+C to terminate the server.")
    print(f"============================================================")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping DevPulse Server...")
        httpd.server_close()
        sys.exit(0)
