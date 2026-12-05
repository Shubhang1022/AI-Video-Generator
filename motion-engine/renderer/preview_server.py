"""
Preview Server for Motion Studio (Bang Motion Engine)
Lightweight HTTP server with zero caching and CORS enabled.
"""
import sys
import os
import argparse
from http.server import HTTPServer, SimpleHTTPRequestHandler

class NoCacheCORSRequestHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

def run_server(port=5178, root_dir=None):
    if root_dir:
        os.chdir(root_dir)
    server_address = ('127.0.0.1', port)
    httpd = HTTPServer(server_address, NoCacheCORSRequestHandler)
    print(f"Motion Studio Preview Server running at: http://127.0.0.1:{port}/")
    print(f"Serving directory: {os.getcwd()}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping preview server...")
        httpd.server_close()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Motion Studio Preview Server")
    parser.add_argument('--port', type=int, default=5178, help="Port to listen on (default: 5178)")
    parser.add_argument('--dir', type=str, default='.', help="Directory to serve")
    args = parser.parse_args()
    run_server(args.port, args.dir)

