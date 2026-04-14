#!/bin/bash
set -euo pipefail

# importar módulos
source config.sh
source lib/utils.sh
source lib/ports.sh
source lib/janus.sh
source lib/redis.sh
source lib/streams.sh

mkdir -p "$STATE_DIR"
touch "$POOL_DB" "$STREAMS_DB" "$STREAM_KEY_DB"

# dependencias
need curl
need awk
need sed
need flock
need redis-cli
need grep
need shuf

case "${1:-}" in
start)
  start_stream "${2:-}" "${3:-}" "${4:-}"
  ;;
stop)
  stop_stream "${2:-}"
  ;;
list)
  list_streams
  ;;
*)
  echo "Uso:"
  echo "$0 start <company> <unit> <cam>"
  echo "$0 stop <id>"
  echo "$0 list"
  ;;
esac


# [Unit]
# Description=Redis Command Executor
# After=redis-server.service


# [Service]
# WorkingDirectory=/home/pc01/Documentos
# ExecStart=/bin/bash -c 'redis-cli --raw subscribe start | while read -r line; do [ "$line" = "subscribe" ] && continue; [ "$line" = "message" ] && continue; [ "$line" = "start" ] && continue; [ -z "$line" ] && continue; cd /home/pc01/Documentos && eval "$line"; done'
# Restart=always

# [Install]
# WantedBy=multi-user.target