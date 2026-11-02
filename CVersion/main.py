"""Usage:
    python main.py                      menu (solo / host / join)
    python main.py host [--port 5555]   host a game for up to 3 friends
    python main.py join 192.168.1.20    join a friend's game
"""
import argparse

from game.app import App
from game.net import DEFAULT_PORT

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", nargs="?", choices=["host", "join"])
    parser.add_argument("address", nargs="?", help="host IP to join")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args()

    start = None
    if args.mode == "host":
        from game.scenes import start_host
        start = lambda app: start_host(app, args.port)          # noqa: E731
    elif args.mode == "join":
        from game.scenes import JoinScene, start_client
        if args.address:
            start = lambda app: start_client(app, args.address, args.port)  # noqa: E731
        else:
            start = JoinScene
    App(start).run()
