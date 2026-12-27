"""Loopback-only, single-device game UI. No third-party runtime required."""
import json
import secrets
import sqlite3
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .auth import AuthService
from .db import Database
from .exceptions import AuthenticationError, CasinoError, ValidationError
from .games import BlackjackRound, play_coinflip, play_roulette
from .services import CasinoService

BET = 10


class Table:
    """One browser session. Never inherit a terminal login."""

    def __init__(self, db):
        self.username = None
        self.hand = None
        self.auth = AuthService(db, self)
        self.casino = CasinoService(db, self.auth)

    def current_username(self):
        return self.username

    def create(self, username):
        self.username = username

    def clear(self):
        self.username = self.hand = None

    def play(self, action, choice=None):
        user = self.auth.require_user()
        result = None
        data = {}
        if action != "state" and user.balance < BET:
            raise ValidationError("balance")
        if action == "spin" and choice in (0, 1, 2):
            result = play_roulette(BET, "number" if choice == 2 else "color",
                                   ["red", "black", "0"][choice])
            data["number"] = result.details["spin"]
        elif action == "flip" and choice in (0, 1):
            sides = ["yazi", "tura"]
            result = play_coinflip(BET, sides[choice])
            data["face"] = sides.index(result.details["result"])
        elif action in ("deal", "hit", "stand"):
            if action == "deal" and not self.hand:
                self.hand = BlackjackRound(BET)
            elif action == "hit" and self.hand:
                self.hand.hit()
            elif action == "stand" and self.hand:
                self.hand.stand()
            else:
                raise ValidationError("hand")
            if self.hand.finished:
                result = self.hand.to_result()
        elif action != "state":
            raise ValidationError("action")

        if self.hand:
            data["cards"] = [self.hand.player_cards, self.hand.visible_dealer_cards()]
            if self.hand.finished:
                self.hand = None
        if result:
            user = self.casino.settle_game(user.username, result)
            data["delta"] = result.net_change
        data["points"] = user.balance
        data["history"] = [
            {"game": row["game"], "d": row["payout"], "total": row["balance_after"],
             "result": json.loads(row["details"]).get("result")}
            for row in self.casino.history_for(user.username, 20)
        ]
        return data


class Server(ThreadingHTTPServer):
    def __init__(self, db):
        db.initialize()
        self.db = db
        self.tables = {}
        self.lock = threading.Lock()
        super().__init__(("127.0.0.1", 0), Handler)
        self.host = f"127.0.0.1:{self.server_port}"
        self.url = "http://" + self.host

    def request_game(self, payload, token):
        action = payload["action"]
        with self.lock:
            if action in ("login", "register"):
                table = Table(self.db)
                name, password = payload["name"], payload["password"]
                if not isinstance(name, str) or not isinstance(password, str):
                    raise ValidationError("input")
                if action == "register":
                    table.auth.register(name, password)
                table.auth.login(name, password)
                key = secrets.token_urlsafe(32)
                self.tables[key] = table
                return dict(table.play("state"), token=key)
            if token not in self.tables:
                raise AuthenticationError("login")
            if action == "logout":
                self.tables.pop(token).auth.logout()
                return {}
            return self.tables[token].play(action, payload.get("choice"))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, body, status=200, kind="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; script-src 'unsafe-inline'; "
                         "style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/" or self.headers.get("Host") != self.server.host:
            return self.reply(b"{}", 404)
        html = Path(__file__).with_name("Cakir.html").read_bytes()
        self.reply(html.replace(b'content="offline"', b'content="local"'), kind="text/html")

    def do_POST(self):
        if (self.path != "/game" or self.headers.get("Host") != self.server.host
                or self.headers.get("Origin") != self.server.url
                or self.headers.get_content_type() != "application/json"):
            return self.reply(b"{}", 403)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size < 4096:
                raise ValueError()
            payload = json.loads(self.rfile.read(size))
            result = self.server.request_game(payload, self.headers.get("X-Session"))
        except AuthenticationError:
            return self.reply(b"{}", 401)
        except (CasinoError, KeyError, TypeError, ValueError, sqlite3.Error):
            return self.reply(b"{}", 400)
        self.reply(json.dumps(result).encode())


def main():
    with Server(Database()) as server:
        print(server.url, flush=True)
        webbrowser.open(server.url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
