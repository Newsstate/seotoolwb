"""
/api/audit_poll?job_id=xxx  — GET
Returns {status: "running"|"done"|"error", data?, message?}
"""

import json, os
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

try:
    from upstash_redis import Redis
    _redis = Redis(
        url=os.environ["UPSTASH_REDIS_REST_URL"],
        token=os.environ["UPSTASH_REDIS_REST_TOKEN"]
    )
    def store_get(key):
        v = _redis.get(key)
        return json.loads(v) if v else None
except Exception:
    from api.audit_start import store_get  # share in-memory store


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed  = urlparse(self.path)
        params  = parse_qs(parsed.query)
        job_id  = (params.get("job_id") or [""])[0]

        if not job_id:
            self._resp(400, {"error": "Missing job_id"})
            return

        record = store_get(job_id)

        if record is None:
            self._resp(200, {"status": "running"})  # not yet stored
            return

        self._resp(200, record)

    def _resp(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass
