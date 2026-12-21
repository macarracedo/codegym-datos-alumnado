"""Prueba las rutas relativas de Pages desde un servidor local temporal."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread

root = Path(__file__).resolve().parents[1]
with TemporaryDirectory() as temp:
    prefix = "codegym-datos-alumnado"
    shutil.copytree(root / "dist", Path(temp) / prefix)
    handler = partial(SimpleHTTPRequestHandler, directory=temp)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/{prefix}/"
        try:
            subprocess.run(
                ["node", "tests/panel.cjs", temp], cwd=root,
                env={**os.environ, "PANEL_URL": url}, check=True,
            )
        finally:
            server.shutdown()
