"""Opens the page on this computer: python studio/page/serve.py"""
import functools, http.server, os, webbrowser
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8017
if __name__ == "__main__":
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    print(f"http://localhost:{PORT}/studio/page/  (Ctrl+C ends it)")
    webbrowser.open(f"http://localhost:{PORT}/studio/page/")
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler).serve_forever()
