import argparse, socket, uvicorn
ap = argparse.ArgumentParser()
ap.add_argument("--host", default="0.0.0.0")
ap.add_argument("--port", type=int, default=8097)
a = ap.parse_args()
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("10.255.255.255", 1)); ip = s.getsockname()[0]
except OSError:
    ip = "127.0.0.1"
print(f"Open http://127.0.0.1:{a.port}  (or http://{ip}:{a.port})")
uvicorn.run("studio.main:app", host=a.host, port=a.port)
