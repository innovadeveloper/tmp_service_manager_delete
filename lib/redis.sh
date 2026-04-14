
# * Publica en Redis los puertos asignados a un stream
# * Permite que otros servicios (ej: encoder) sepan dónde enviar RTP
# * Canal usado: `ports`
redis_publish_ports() {

  local mpid="$1"
  local v_rtp="$2"
  local a_rtp="$3"

payload="$(cat <<EOF
{"mpid":$mpid,"video_port":$v_rtp,"audio_port":$a_rtp}
EOF
)"

redis-cli -h "$REDIS_HOST" -p "$REDIS_PORT" \
PUBLISH "$REDIS_CHANNEL" "$payload" >/dev/null

}