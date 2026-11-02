"""Super simple multiplayer over TCP sockets (as in the Network Programming deck).

Model: the HOST runs the only real World (authoritative server).
  client -> host : {"type": "input", ...PlayerInput...}     every frame
  host -> client : {"type": "welcome", "pid": n}            once, on connect
  host -> client : {"type": "state", ...snapshot...}        every tick
Messages are JSON, one per line ("\\n" marks the end of a message, because
TCP is a byte stream and doesn't keep message boundaries).
Each connection has its own reader/sender threads so the game loop never blocks.
"""
import json
import socket
import threading
from types import SimpleNamespace

from pygame.math import Vector2

from .input import PlayerInput

DEFAULT_PORT = 5555
MAX_PLAYERS = 4


def encode(msg):
    return (json.dumps(msg, separators=(",", ":")) + "\n").encode()


def local_ip():
    """Best guess of this machine's LAN address (no packet is actually sent)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


class _Connection:
    """One socket plus a sender thread that always sends the newest message."""

    def __init__(self, sock, on_line, on_close):
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock = sock
        self.alive = True
        self._outbox = None
        self._queue = []                 # messages that must not be skipped
        self._wake = threading.Event()
        self._on_line = on_line
        self._on_close = on_close
        threading.Thread(target=self._reader, daemon=True).start()
        threading.Thread(target=self._sender, daemon=True).start()

    def send(self, msg):
        """Reliable message (sent in order)."""
        self._queue.append(encode(msg))
        self._wake.set()

    def send_latest(self, msg):
        """State updates: if the network is slow, older ones are dropped."""
        self._outbox = encode(msg)
        self._wake.set()

    def _sender(self):
        try:
            while self.alive:
                self._wake.wait(0.5)
                self._wake.clear()
                while self._queue:
                    self.sock.sendall(self._queue.pop(0))
                data, self._outbox = self._outbox, None
                if data:
                    self.sock.sendall(data)
        except OSError:
            pass
        self.close()

    def _reader(self):
        try:
            with self.sock.makefile("r", encoding="utf-8") as f:
                for line in f:
                    self._on_line(json.loads(line))
        except (OSError, ValueError):
            pass
        self.close()

    def close(self):
        if not self.alive:
            return
        self.alive = False
        self._wake.set()
        try:
            self.sock.shutdown(socket.SHUT_RDWR)   # wakes the reader thread too
        except OSError:
            pass
        self.sock.close()
        self._on_close()


class Server:
    """Accepts up to 3 friends. Player 0 is the host itself."""

    def __init__(self, port=DEFAULT_PORT):
        self.port = port
        self.lock = threading.Lock()
        self.clients = {}            # pid -> _Connection
        self.inputs = {}             # pid -> latest PlayerInput
        self.joined = []             # pids that connected since last poll
        self.left = []               # pids that disconnected since last poll
        self.listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.listener.bind(("0.0.0.0", port))
        self.listener.listen()
        self.running = True
        threading.Thread(target=self._accept_loop, daemon=True).start()

    def _accept_loop(self):
        while self.running:
            try:
                sock, addr = self.listener.accept()
            except OSError:
                break
            with self.lock:
                free = [p for p in range(1, MAX_PLAYERS) if p not in self.clients]
            if not free:
                sock.sendall(encode({"type": "full"}))
                sock.close()
                continue
            pid = free[0]
            conn = _Connection(sock,
                               on_line=lambda msg, pid=pid: self._on_message(pid, msg),
                               on_close=lambda pid=pid: self._on_disconnect(pid))
            with self.lock:
                self.clients[pid] = conn
                self.inputs[pid] = PlayerInput()
                self.joined.append(pid)
            conn.send({"type": "welcome", "pid": pid})
            print(f"[server] player {pid} joined from {addr[0]}")

    def _on_message(self, pid, msg):
        if msg.get("type") != "input":
            return
        intent = PlayerInput.from_dict(msg)
        with self.lock:
            old = self.inputs.get(pid)
            if old is not None and old.reload:      # keep a reload press until used
                intent.reload = True
            self.inputs[pid] = intent

    def _on_disconnect(self, pid):
        with self.lock:
            if self.clients.pop(pid, None) is not None:
                self.inputs.pop(pid, None)
                self.left.append(pid)
                print(f"[server] player {pid} left")

    def poll(self):
        """Returns (joined, left, inputs) for the game loop."""
        with self.lock:
            joined, self.joined = self.joined, []
            left, self.left = self.left, []
            inputs = {pid: PlayerInput(i.move, i.aim, i.fire, i.reload)
                      for pid, i in self.inputs.items()}
            for i in self.inputs.values():
                i.reload = False                     # a reload press is used once
        return joined, left, inputs

    def broadcast(self, msg):
        with self.lock:
            conns = list(self.clients.values())
        for c in conns:
            c.send_latest(msg)

    def close(self):
        self.running = False
        try:
            self.listener.close()
        except OSError:
            pass
        with self.lock:
            conns = list(self.clients.values())
        for c in conns:
            c.close()


class Client:
    def __init__(self, host, port=DEFAULT_PORT, timeout=5.0):
        sock = socket.create_connection((host, port), timeout=timeout)
        sock.settimeout(None)
        self.pid = None
        self.state = None            # latest snapshot dict
        self.connected = True
        self.full = False
        self.conn = _Connection(sock, self._on_message, self._on_close)

    def _on_message(self, msg):
        kind = msg.get("type")
        if kind == "welcome":
            self.pid = msg["pid"]
        elif kind == "state":
            self.state = msg
        elif kind == "full":
            self.full = True

    def _on_close(self):
        self.connected = False

    def send_input(self, intent):
        msg = intent.to_dict()
        msg["type"] = "input"
        self.conn.send_latest(msg)

    def close(self):
        self.conn.close()


# --- snapshots ---------------------------------------------------------------
def _r(v):
    return round(v, 1)


def snapshot(world, kills, game_over):
    """Everything a client needs to draw one frame."""
    return {
        "type": "state",
        "time": _r(world.time),
        "kills": kills,
        "over": game_over,
        "players": [[p.pid, _r(p.pos.x), _r(p.pos.y), round(p.facing.x, 2), round(p.facing.y, 2),
                     _r(p.hp), int(p.alive), _r(p.muzzle_flash * 100), _r(p.hurt_flash * 100),
                     p.weapon.spec.name, p.weapon.ammo, p.weapon.reserve, int(p.weapon.reloading)]
                    for p in world.players.values()],
        "zombies": [[z.id, _r(z.pos.x), _r(z.pos.y), round(z.facing.x, 2), round(z.facing.y, 2),
                     z.state, _r(z.timer), int(z.hit_flash > 0), int(z.has_hit), _r(z.anim)]
                    for z in world.zombies],
        "bullets": [[_r(b.pos.x), _r(b.pos.y), _r(b.velocity.x), _r(b.velocity.y)]
                    for b in world.bullets],
    }


class RemoteWorld:
    """Rebuilds just enough of a World from a snapshot for the Renderer."""

    def __init__(self, tilemap):
        self.map = tilemap
        self.time = 0.0
        self.players = {}
        self.zombies = []
        self.bullets = []
        self.kills = 0
        self.over = False

    def apply(self, s):
        from .settings import PLAYER_COLORS
        self.time = s["time"]
        self.kills = s["kills"]
        self.over = s["over"]
        players = {}
        for (pid, x, y, fx, fy, hp, alive, muzzle, hurt, wname, ammo, reserve, reloading) in s["players"]:
            players[pid] = SimpleNamespace(
                pid=pid, pos=Vector2(x, y), facing=Vector2(fx, fy), hp=hp, alive=bool(alive),
                muzzle_flash=muzzle / 100, hurt_flash=hurt / 100,
                color=PLAYER_COLORS[pid % len(PLAYER_COLORS)],
                weapon=SimpleNamespace(spec=SimpleNamespace(name=wname), ammo=ammo,
                                       reserve=reserve, reloading=bool(reloading)))
        self.players = players
        self.zombies = [SimpleNamespace(id=zid, pos=Vector2(x, y), facing=Vector2(fx, fy), state=state,
                                        timer=timer, hit_flash=flash * 0.1, has_hit=bool(has_hit),
                                        anim=anim, alive=state != "dead")
                        for (zid, x, y, fx, fy, state, timer, flash, has_hit, anim) in s["zombies"]]
        self.bullets = [SimpleNamespace(pos=Vector2(x, y), velocity=Vector2(vx, vy))
                        for (x, y, vx, vy) in s["bullets"]]
