from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):
        super().__init__(*a,directory='dist',**kw)
    def do_GET(self):
        prefix='/magistr-code-library/'
        if not urlsplit(self.path).path.startswith(prefix):
            self.send_error(404)
            return
        self.path=self.path[len(prefix)-1:]
        try:
            super().do_GET()
        except (BrokenPipeError, ConnectionResetError):
            pass  # Intentional cancellation when a worker stops.
    def log_message(self,*args):
        pass

ThreadingHTTPServer(('127.0.0.1',4173),Handler).serve_forever()
