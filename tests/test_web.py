import secrets

import pytest

from cakir_casino.exceptions import AuthenticationError, ValidationError
from cakir_casino.web import Server


def test_no_automatic_admin(services):
    db = services["db"]
    assert not db.fetch_all("SELECT id FROM users")
    auth = services["auth"]
    auth.register("owner", secrets.token_hex(), first_admin=True, is_admin=True)
    with pytest.raises(ValidationError):
        auth.register("other", secrets.token_hex(), first_admin=True, is_admin=True)


def test_browser_account_and_rounds(services, monkeypatch):
    from cakir_casino import web

    real_round = web.BlackjackRound
    monkeypatch.setattr(web, "BlackjackRound", lambda bet: real_round(
        bet, deck=["9S", "7D", "4H", "9C", "5S", "AC"]
    ))
    with Server(services["db"]) as server:
        call = server.request_game
        account = {"name": "player01", "password": secrets.token_hex()}
        key = call(dict(account, action="register"), None)["token"]
        assert services["auth"].current_user() is None
        assert call({"action": "deal"}, key)["cards"][1] == ["7D", "??"]
        assert not call({"action": "hit"}, key)["history"]
        result = call({"action": "stand"}, key)
        assert result["points"] == 1010
        with pytest.raises(ValidationError):
            call({"action": "stand"}, key)
        wheel = call({"action": "spin", "choice": 2}, key)
        assert wheel["delta"] == (350 if wheel["number"] == 0 else -10)
        coin = call({"action": "flip", "choice": 0}, key)
        assert coin["delta"] == (10 if coin["face"] == 0 else -10)
        assert coin["points"] == 1010 + wheel["delta"] + coin["delta"]
        call({"action": "logout"}, key)
        with pytest.raises(AuthenticationError):
            call({"action": "state"}, key)
        restored = call(dict(account, action="login"), None)
        assert restored["points"] == coin["points"]
        assert [r["game"] for r in restored["history"]] == [
            "coinflip", "roulette", "blackjack"
        ]
