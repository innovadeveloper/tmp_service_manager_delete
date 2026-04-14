"""
Reemplaza lib/redis.sh — publicación de puertos en el canal configurado.
"""
import json

import redis

from config import settings


def publish_ports(mpid: int, v_rtp: int, a_rtp: int) -> None:
    """Publica en Redis el payload que el encoder necesita para iniciar RTP."""
    client = redis.Redis(host=settings.redis_host, port=settings.redis_port)
    payload = json.dumps({"mpid": mpid, "video_port": v_rtp, "audio_port": a_rtp})
    client.publish(settings.redis_channel, payload)
    client.close()
