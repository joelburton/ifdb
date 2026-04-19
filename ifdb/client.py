from __future__ import annotations

import requests

from .exceptions import IFDBAuthError, IFDBError, IFDBNotFoundError
from .models import (
    Download,
    Game,
    GameTag,
    SearchCompetition,
    SearchGame,
    SearchList,
    SearchMember,
    SearchPoll,
    SearchTag,
)

_BASE = "https://ifdb.org"
_USER_AGENT = "ifdb-python/0.1 (https://github.com/joelm/ifdb)"


class IFDBClient:
    def __init__(self, email: str | None = None, password: str | None = None) -> None:
        self._session = requests.Session()
        self._session.headers["User-Agent"] = _USER_AGENT
        if email and password:
            self._session.auth = (email, password)

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def search_games(self, query: str) -> list[SearchGame]:
        data = self._search("game", query)
        return [SearchGame.model_validate(g) for g in data.get("games", [])]

    def search_lists(self, query: str) -> list[SearchList]:
        data = self._search("list", query)
        return [SearchList.model_validate(l) for l in data.get("lists", [])]

    def search_polls(self, query: str) -> list[SearchPoll]:
        data = self._search("poll", query)
        return [SearchPoll.model_validate(p) for p in data.get("polls", [])]

    def search_competitions(self, query: str) -> list[SearchCompetition]:
        data = self._search("comp", query)
        return [SearchCompetition.model_validate(c) for c in data.get("competitions", [])]

    def search_members(self, query: str) -> list[SearchMember]:
        data = self._search("member", query)
        return [SearchMember.model_validate(m) for m in data.get("members", [])]

    def search_tags(self, query: str) -> list[SearchTag]:
        data = self._search("tag", query)
        return [SearchTag.model_validate(t) for t in data.get("tags", [])]

    def _search(self, type_flag: str, query: str) -> dict:
        resp = self._session.get(
            f"{_BASE}/search",
            params={"json": "", type_flag: "", "searchfor": query},
        )
        resp.raise_for_status()
        return resp.json()

    # ------------------------------------------------------------------
    # View game
    # ------------------------------------------------------------------

    def get_game(self, *, tuid: str | None = None, ifid: str | None = None) -> Game:
        if tuid is None and ifid is None:
            raise ValueError("Provide either tuid or ifid")

        params: dict = {"json": ""}
        if tuid:
            params["id"] = tuid
        else:
            params["ifid"] = ifid

        resp = self._session.get(f"{_BASE}/viewgame", params=params)

        if resp.status_code == 404:
            raise IFDBNotFoundError(f"Game not found: tuid={tuid!r} ifid={ifid!r}")
        resp.raise_for_status()

        raw = resp.json()
        if "error" in raw:
            self._raise_api_error(raw["error"])

        return self._parse_game(raw)

    def _parse_game(self, raw: dict) -> Game:
        ifdb = raw.get("ifdb", {})
        biblio = raw.get("bibliographic", {})
        ident = raw.get("identification", {})
        contacts_raw = raw.get("contacts", {})
        # contacts is a dict when present, empty list when absent
        contacts = contacts_raw if isinstance(contacts_raw, dict) else {}

        coverart = ifdb.get("coverart") or {}
        downloads_raw = ifdb.get("downloads") or {}
        links_raw = downloads_raw.get("links") or []

        flat: dict = {
            "tuid": ifdb.get("tuid"),
            "ifids": ident.get("ifids", []),
            "format": ident.get("format"),
            "title": biblio.get("title"),
            "author": biblio.get("author"),
            "language": biblio.get("language"),
            "firstpublished": biblio.get("firstpublished"),
            "genre": biblio.get("genre"),
            "description": biblio.get("description"),
            "link": ifdb.get("link"),
            "url": contacts.get("url"),
            "primaryPlayOnlineUrl": ifdb.get("primaryPlayOnlineUrl"),
            "cover_art_url": coverart.get("url"),
            "averageRating": ifdb.get("averageRating"),
            "starRating": ifdb.get("starRating"),
            "ratingCountAvg": ifdb.get("ratingCountAvg"),
            "ratingCountTot": ifdb.get("ratingCountTot"),
            "playTimeInMinutes": ifdb.get("playTimeInMinutes"),
            "downloads": [Download.model_validate(lnk) for lnk in links_raw],
            "tags": [GameTag.model_validate(t) for t in ifdb.get("tags", [])],
        }
        return Game.model_validate(flat)

    # ------------------------------------------------------------------
    # Tag game (authenticated)
    # ------------------------------------------------------------------

    def set_game_tags(self, tuid: str, tags: list[str]) -> None:
        """Replace the authenticated user's tags on a game.

        Pass an empty list to remove all tags.
        To append without removing existing tags, fetch first:
            current = {t.name for t in client.get_game(tuid=tuid).tags}
            client.set_game_tags(tuid, list(current | {"new tag"}))
        """
        if not self._session.auth:
            raise IFDBAuthError("set_game_tags requires authentication")

        resp = self._session.post(
            f"{_BASE}/taggame",
            json={"id": tuid, "tags": tags},
        )

        if resp.status_code == 401:
            raise IFDBAuthError("Invalid credentials")
        if not resp.ok:
            raise IFDBError(f"taggame failed ({resp.status_code}): {resp.text}")

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _raise_api_error(self, error: dict) -> None:
        code = error.get("errorCode", "")
        message = error.get("errorMessage", str(error))
        if code == "notFound":
            raise IFDBNotFoundError(message)
        raise IFDBError(f"{code}: {message}")
