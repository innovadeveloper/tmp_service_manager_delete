# * Crea una sesión nueva en el servidor Janus
# * Devuelve el `session_id`
# * Falla si no puede crearse la sesión
janus_create_session() {

  local resp sid

  resp="$(curl -sS -X POST "$JANUS_HTTP" \
  -H "Content-Type: application/json" \
  -d '{"janus":"create","transaction":"t1"}')"

  sid="$(json_get_num "$resp")"

  [ -n "$sid" ] || {
    echo "No pude crear sesión Janus"
    exit 1
  }

  echo "$sid"
}

# * Conecta (attach) la sesión al plugin `streaming` de Janus
# * Devuelve el `handle_id`
# * Necesario antes de crear un stream
janus_attach_streaming() {

  local sid="$1"
  local resp hid

  resp="$(curl -sS -X POST "${JANUS_HTTP}/${sid}" \
  -H "Content-Type: application/json" \
  -d '{"janus":"attach","plugin":"janus.plugin.streaming","transaction":"t2"}')"

  hid="$(json_get_num "$resp")"

  [ -n "$hid" ] || {
    echo "No pude attach streaming"
    exit 1
  }

  echo "$hid"
}

# * Elimina una sesión en Janus
# * Se usa para limpiar recursos después de operaciones

janus_destroy_session() {

  local sid="$1"

  curl -sS -X POST "${JANUS_HTTP}/${sid}" \
  -H "Content-Type: application/json" \
  -d '{"janus":"destroy","transaction":"ds"}' >/dev/null 2>&1 || true
}

# * Crea un **stream RTP (mountpoint)** en Janus
# * Configura:

#   * Puerto de video y audio
#   * Códecs (H264, Opus)
#   * Nombre y descripción (empresa/unidad/cámara)
# * Falla si Janus no responde con éxito
janus_create_mountpoint() {

  local sid="$1"
  local hid="$2"
  local mpid="$3"

  local v_rtp="$4"
  local a_rtp="$5"
  local company="$6"
  local unit="$7"
  local cam="$8"

  local body resp

body="$(cat <<EOF
{
 "janus":"message",
 "transaction":"t3",
 "body":{
   "request":"create",
   "type":"rtp",
   "id":${mpid},
   "name":"CAMERA-${mpid}",
   "description":"${company}-${unit}-${cam}",
   "video":true,
   "videoport":${v_rtp},
   "videopt":96,
   "videocodec":"h264",
   "videortpmap":"H264/90000",
   "audio":true,
   "audioport":${a_rtp},
   "audiopt":111,
   "audiocodec":"opus",
   "audiortpmap":"opus/48000/2"
 }
}
EOF
)"

resp="$(curl -sS -X POST "${JANUS_HTTP}/${sid}/${hid}" \
-H "Content-Type: application/json" \
-d "$body")"

echo "$resp" | grep -Eq '"janus"[[:space:]]*:[[:space:]]*"success"' || {
echo "No pude crear mountpoint"
echo "$resp"
exit 1
}

}

# * Elimina un stream existente usando su `id`
# * Internamente:

#   1. Crea sesión
#   2. Se conecta al plugin
#   3. Envía request `destroy`
#   4. Cierra sesión
janus_destroy_mountpoint_by_id() {

  local mpid="$1"
  local sid hid resp

  sid="$(janus_create_session)"
  hid="$(janus_attach_streaming "$sid")"

resp="$(curl -sS -X POST "${JANUS_HTTP}/${sid}/${hid}" \
-H "Content-Type: application/json" \
-d "{
\"janus\":\"message\",
\"transaction\":\"t4\",
\"body\":{\"request\":\"destroy\",\"id\":$mpid}
}")"

echo "$resp"

janus_destroy_session "$sid"

}
