#!/usr/bin/env python3
# Krimson RP v6.0 - файлы + мультиплеер (7 машин)
import http.server, socketserver, json, os, threading, time

PORT = 1177
os.chdir(os.path.dirname(os.path.abspath(__file__)))
LOCK = threading.Lock()
ACC = "accounts.json"
accs = {}
if os.path.exists(ACC):
    try:
        accs = json.load(open(ACC))
    except Exception:
        accs = {}

CARS = [
    {"x": 1.5,  "z": 1.5,  "yaw": 0,    "driver": None},
    {"x": 1.5,  "z": 17.5, "yaw": 0,    "driver": None},
    {"x": 17.5, "z": 1.5,  "yaw": 1.57, "driver": None},
    {"x": 17.5, "z": 17.5, "yaw": 0,    "driver": None},
    {"x": 33.5, "z": 9.5,  "yaw": 1.57, "driver": None},
    {"x": 33.5, "z": 25.5, "yaw": 1.57, "driver": None},
    {"x": 9.5,  "z": 33.5, "yaw": 0,    "driver": None},
]
players = {}

def save():
    try:
        json.dump(accs, open(ACC, "w"))
    except Exception:
        pass

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0) or 0)
        try:
            d = json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            d = {}
        p = self.path.split("?")[0]
        out = {"ok": False}
        if p == "/api/reg":
            nm, pw = d.get("name", ""), d.get("pass", "")
            if nm and pw:
                with LOCK:
                    if nm in accs:
                        out = {"ok": False, "err": "ник занят"}
                    else:
                        accs[nm] = pw
                        save()
                        out = {"ok": True}
        elif p == "/api/login":
            nm, pw = d.get("name", ""), d.get("pass", "")
            with LOCK:
                if accs.get(nm) == pw:
                    out = {"ok": True}
                else:
                    out = {"ok": False, "err": "неверный логин"}
        elif p == "/api/sync":
            nm = d.get("name", "")
            with LOCK:
                now = time.time()
                for k in list(players):
                    if now - players[k]["t"] > 8:
                        del players[k]
                if nm:
                    players[nm] = {"x": d.get("x", 0), "z": d.get("z", 0),
                                   "yaw": d.get("yaw", 0), "car": d.get("car"),
                                   "caw": d.get("caw", 0),
                                   "moving": bool(d.get("moving")), "t": now}
                for c in CARS:
                    c["driver"] = None
                for k, v in players.items():
                    ci = v.get("car")
                    if ci is not None and 0 <= ci < len(CARS):
                        CARS[ci]["driver"] = k
                        CARS[ci]["x"] = v["x"]
                        CARS[ci]["z"] = v["z"]
                        CARS[ci]["yaw"] = v.get("caw", 0)
                out = {"ok": True,
                       "players": [dict(name=k, x=v["x"], z=v["z"], yaw=v["yaw"],
                                        car=v["car"], moving=v["moving"])
                                   for k, v in players.items() if k != nm],
                       "cars": CARS}
        body = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except Exception:
            pass

class Quiet(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def handle_error(self, request, client_address):
        pass  # обрыв соединения — не ошибка сервера, трассировка не нужна


with Quiet(("0.0.0.0", PORT), H) as httpd:
    print("Krimson RP v6.0 server on 0.0.0.0:%d (multiplayer, 7 cars)" % PORT)
    httpd.serve_forever()
