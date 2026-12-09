import argparse, os, secrets, socket, uvicorn
ap = argparse.ArgumentParser()
ap.add_argument("--lan", action="store_true", help="allow phones and tablets on your Wi-Fi")
ap.add_argument("--port", type=int, default=8097)
a = ap.parse_args()
if a.lan:
    os.environ.setdefault("STUDIO_PASSWORD", secrets.token_urlsafe(9))
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("10.255.255.255", 1)); ip = s.getsockname()[0]
    except OSError:
        ip = "your-computer-ip"
    print(f"\nOn your phone open http://{ip}:{a.port}\nUsername: any   Password: {os.environ['STUDIO_PASSWORD']}\n"
          "Use only on a network you trust (the connection is not encrypted).\n")
else:
    os.environ.pop("STUDIO_PASSWORD", None)
    print(f"Open http://127.0.0.1:{a.port}")
uvicorn.run("studio.main:app", host="0.0.0.0" if a.lan else "127.0.0.1", port=a.port)
