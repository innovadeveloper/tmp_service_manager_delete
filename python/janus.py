"""
Cliente HTTP para Janus Gateway.
Reemplaza lib/janus.sh — cada función bash → método de JanusClient.
"""
import random

import httpx

from config import settings


class JanusError(RuntimeError):
    pass


class JanusClient:
    def __init__(self, base_url: str = settings.janus_http) -> None:
        self._base = base_url.rstrip("/")
        self._http = httpx.Client(timeout=10)

    # ── sesión ───────────────────────────────────────────────────────────────

    def create_session(self) -> int:
        resp = self._post(self._base, {"janus": "create", "transaction": "t1"})
        return self._extract_id(resp, "create_session")

    def destroy_session(self, session_id: int) -> None:
        try:
            self._post(
                f"{self._base}/{session_id}",
                {"janus": "destroy", "transaction": "ds"},
            )
        except Exception:
            pass  # best-effort cleanup, igual que `|| true` en bash

    # ── plugin ───────────────────────────────────────────────────────────────

    def attach_streaming(self, session_id: int) -> int:
        resp = self._post(
            f"{self._base}/{session_id}",
            {
                "janus": "attach",
                "plugin": "janus.plugin.streaming",
                "transaction": "t2",
            },
        )
        return self._extract_id(resp, "attach_streaming")

    # ── mountpoints ──────────────────────────────────────────────────────────

    def create_mountpoint(
        self,
        session_id: int,
        handle_id: int,
        mpid: int,
        v_rtp: int,
        a_rtp: int,
        company: str,
        unit: str,
        cam: str,
    ) -> None:
        body = {
            "janus": "message",
            "transaction": "t3",
            "body": {
                "request": "create",
                "type": "rtp",
                "id": mpid,
                "name": f"CAMERA-{mpid}",
                "description": f"{company}-{unit}-{cam}",
                "video": True,
                "videoport": v_rtp,
                "videopt": 96,
                "videocodec": "h264",
                "videortpmap": "H264/90000",
                "audio": True,
                "audioport": a_rtp,
                "audiopt": 111,
                "audiocodec": "opus",
                "audiortpmap": "opus/48000/2",
            },
        }
        resp = self._post(f"{self._base}/{session_id}/{handle_id}", body)
        if resp.get("janus") != "success":
            raise JanusError(f"No pude crear mountpoint: {resp}")

    def destroy_mountpoint(self, mpid: int) -> None:
        session_id = self.create_session()
        handle_id = self.attach_streaming(session_id)
        try:
            self._post(
                f"{self._base}/{session_id}/{handle_id}",
                {
                    "janus": "message",
                    "transaction": "t4",
                    "body": {"request": "destroy", "id": mpid},
                },
            )
        finally:
            self.destroy_session(session_id)

    # ── helpers ──────────────────────────────────────────────────────────────

    def _post(self, url: str, payload: dict) -> dict:
        response = self._http.post(url, json=payload)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def _extract_id(resp: dict, ctx: str) -> int:
        try:
            return int(resp["data"]["id"])
        except (KeyError, TypeError, ValueError) as exc:
            raise JanusError(f"No pude obtener ID en {ctx}: {resp}") from exc

    def close(self) -> None:
        self._http.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


def random_mpid() -> int:
    """Equivalente a: shuf -i 100000000-999999999 -n 1"""
    return random.randint(100_000_000, 999_999_999)
