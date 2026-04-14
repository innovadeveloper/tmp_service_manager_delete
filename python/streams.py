"""
Lógica de negocio principal.
Reemplaza lib/streams.sh + lib/ports.sh — start / stop / list.
"""
from dataclasses import dataclass

from filelock import FileLock

from config import settings
from db import (
    allocated_ports,
    delete_stream,
    find_stream_by_id,
    find_stream_by_key,
    free_ports,
    list_all_streams,
    reserve_ports,
    save_stream,
)
from janus import JanusClient, random_mpid
from redis_client import publish_ports


@dataclass
class StreamResult:
    mpid: int
    v_rtp: int
    a_rtp: int
    reused: bool


def _pick_port_block() -> tuple[int, int]:
    """
    Equivalente a pick_block2(): dos puertos consecutivos libres dentro del rango.
    Consulta directamente la DB para evitar race conditions con el lock activo.
    """
    used = allocated_ports()
    for base in range(settings.range_start, settings.range_end):
        if base not in used and (base + 1) not in used:
            return base, base + 1
    raise RuntimeError("No hay puertos disponibles en el rango configurado")


def start_stream(company: str, unit: str, cam: str) -> StreamResult:
    lock_path = f"{settings.state_dir}/streams.lock"

    with FileLock(lock_path):
        # ── reutilizar si ya existe ──────────────────────────────────────────
        row = find_stream_by_key(company, unit, cam)
        if row:
            publish_ports(row["mpid"], row["v_rtp"], row["a_rtp"])
            return StreamResult(
                mpid=row["mpid"],
                v_rtp=row["v_rtp"],
                a_rtp=row["a_rtp"],
                reused=True,
            )

        # ── crear nuevo ─────────────────────────────────────────────────────
        v_rtp, a_rtp = _pick_port_block()
        mpid = random_mpid()

        with JanusClient() as janus:
            session_id = janus.create_session()
            handle_id = janus.attach_streaming(session_id)
            janus.create_mountpoint(session_id, handle_id, mpid, v_rtp, a_rtp, company, unit, cam)
            janus.destroy_session(session_id)

        reserve_ports(v_rtp, a_rtp)
        save_stream(mpid, v_rtp, a_rtp, company, unit, cam)

    publish_ports(mpid, v_rtp, a_rtp)
    return StreamResult(mpid=mpid, v_rtp=v_rtp, a_rtp=a_rtp, reused=False)


def stop_stream(mpid: int) -> None:
    row = find_stream_by_id(mpid)
    if not row:
        raise ValueError(f"No existe stream con id {mpid}")

    with JanusClient() as janus:
        janus.destroy_mountpoint(mpid)

    free_ports(row["v_rtp"], row["a_rtp"])
    delete_stream(mpid)


def list_streams() -> list[dict]:
    return [dict(r) for r in list_all_streams()]
