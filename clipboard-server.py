#!/usr/bin/env python3
from http.server import HTTPServer, BaseHTTPRequestHandler
import subprocess
import shutil
import os
import sys

# (copy_cmd, paste_cmd, required_env)
CLIPBOARD_TOOLS = [
    (["wl-copy"],                      ["wl-paste"],                      "WAYLAND_DISPLAY"),
    (["xclip", "-selection", "clipboard", "-in"],
     ["xclip", "-selection", "clipboard", "-out"],                        "DISPLAY"),
    (["xsel", "--clipboard", "--input"],
     ["xsel", "--clipboard", "--output"],                                 "DISPLAY"),
    (["xdotool", "type", "--clearmodifiers", "--file", "-"],
     ["xdotool", "getactivewindow", "getwindowname"],                     "DISPLAY"),
]

def detect_tool() -> tuple[list[str], list[str]] | None:
    for copy_cmd, paste_cmd, env_var in CLIPBOARD_TOOLS:
        binary = copy_cmd[0]
        if not shutil.which(binary):
            continue
        if env_var and not os.environ.get(env_var):
            continue
        # verify copy works
        try:
            r = subprocess.run(copy_cmd, input=b"", capture_output=True, timeout=2)
            if r.returncode == 0:
                return copy_cmd, paste_cmd
        except Exception:
            continue
    return None

tools = detect_tool()
if tools is None:
    print("ERROR: no clipboard tool available", file=sys.stderr)
    sys.exit(1)

copy_cmd, paste_cmd = tools
print(f"Using clipboard tool: {copy_cmd[0]}")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args): pass

    def do_POST(self):
        data = self.rfile.read(int(self.headers["Content-Length"]))
        r = subprocess.run(copy_cmd, input=data, capture_output=True)
        code = 200 if r.returncode == 0 else 500
        self.send_response(code)
        self.end_headers()

    def do_GET(self):
        r = subprocess.run(paste_cmd, capture_output=True)
        if r.returncode != 0:
            self.send_response(500)
            self.end_headers()
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(r.stdout)


HTTPServer(("127.0.0.1", 9191), Handler).serve_forever()
