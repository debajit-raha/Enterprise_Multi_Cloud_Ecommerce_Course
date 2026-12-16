#!/usr/bin/env python3
"""Minimal real TLS server requiring client certificates for the slice 41 mTLS lab."""
import json
import ssl
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

port = int(sys.argv[1])
cert = sys.argv[2]
key = sys.argv[3]
ca = sys.argv[4]

context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.minimum_version = ssl.TLSVersion.TLSv1_3
context.load_cert_chain(certfile=cert, keyfile=key)
context.load_verify_locations(cafile=ca)
context.verify_mode = ssl.CERT_REQUIRED


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/health":
            self.send_response(404)
            self.end_headers()
            return
        body = json.dumps({"status": "UP", "mtls": True, "tls": self.connection.version()}, separators=(",", ":")).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        return


server = HTTPServer(("127.0.0.1", port), Handler)
server.socket = context.wrap_socket(server.socket, server_side=True)
print(f"mtls-lab listening on {port}", flush=True)
server.serve_forever()
