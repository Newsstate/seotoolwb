"""
/api/audit_start  — POST {url, name, email}
Returns {job_id} immediately. The client polls /api/audit_poll?job_id=xxx
"""

import json, uuid, os
from http.server import BaseHTTPRequestHandler

# We store job state in Vercel KV if available, else a module-level dict
# For production: pip install upstash-redis and set UPSTASH_REDIS_REST_URL + TOKEN
try:
    from upstash_redis import Redis
    _redis = Redis(
        url=os.environ["UPSTASH_REDIS_REST_URL"],
        token=os.environ["UPSTASH_REDIS_REST_TOKEN"]
    )
    def store_set(key, val):
        _redis.set(key, json.dumps(val), ex=3600)
    def store_get(key):
        v = _redis.get(key)
        return json.loads(v) if v else None
except Exception:
    # Fallback: in-memory (works for single-serverless-invocation demos)
    _mem: dict = {}
    def store_set(key, val): _mem[key] = val
    def store_get(key):      return _mem.get(key)


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            body   = json.loads(self.rfile.read(length))
            url    = body.get("url", "").strip()
            name   = body.get("name", "").strip()
            email  = body.get("email", "").strip()

            if not url or not name or not email:
                self._resp(400, {"error": "Missing fields"})
                return

            job_id = str(uuid.uuid4())
            store_set(job_id, {"status": "running", "name": name, "email": email})

            # Trigger the long-running function asynchronously via HTTP
            # (Vercel will run it in a separate serverless invocation)
            import threading, urllib.request
            host = self.headers.get("Host", "localhost")
            scheme = "https" if "vercel.app" in host or "localhost" not in host else "http"
            run_url = f"{scheme}://{host}/api/audit_run"

            def trigger():
                try:
                    req = urllib.request.Request(
                        run_url,
                        data=json.dumps({"url": url, "job_id": job_id}).encode(),
                        headers={"Content-Type": "application/json"},
                        method="POST"
                    )
                    urllib.request.urlopen(req, timeout=310)
                except Exception:
                    pass  # audit_run stores its own error

            threading.Thread(target=trigger, daemon=True).start()

            self._resp(200, {"job_id": job_id})

        except Exception as e:
            self._resp(500, {"error": str(e)})

    def _resp(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, *args):
        pass
