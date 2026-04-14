

# Función principal para crear o reutilizar streams.

# Hace varias cosas:

# 1. **Genera una clave única**

#    * Formato: `company:unit:cam`

# 2. **Bloquea ejecución (`flock`)**

#    * Evita condiciones de carrera (dos procesos usando mismos puertos)

# 3. **Revisa si el stream ya existe**

#    * Si existe:

#      * Reutiliza puertos
#      * Publica en Redis
#      * No crea nada nuevo

# 4. **Si no existe:**

#    * Busca puertos libres
#    * Genera ID aleatorio (`mpid`)
#    * Crea sesión en Janus
#    * Crea mountpoint

# 5. **Guarda estado en archivos**

#    * `pool.db` → puertos usados
#    * `streams.db` → info completa
#    * `stream_keys.db` → índice por clave lógica

# 6. **Publica en Redis**

#    * Para que el encoder empiece a enviar RTP


start_stream() {

local company="${1:-}"
local unit="${2:-}"
local cam="${3:-}"

local stream_key="${company}:${unit}:${cam}"
local line mpid v_rtp a_rtp sid hid ports

exec 9>"$LOCK"
flock 9

# buscar si ya existe stream activo para esa empresa/unidad

line="$(grep "^${stream_key}|" "$STREAM_KEY_DB" || true)"

if [ -n "$line" ]; then
    IFS='|' read -r _ mpid v_rtp a_rtp <<< "$line"

    flock -u 9

    redis_publish_ports "$mpid" "$v_rtp" "$a_rtp"

    echo ""
    echo "Stream reutilizado"
    echo "Key: $stream_key"
    echo "Stream ID: $mpid"
    echo "Video RTP port: $v_rtp"
    echo "Audio RTP port: $a_rtp"
    return 0
  fi

# si no existe, reservar puertos

ports="$(pick_block2)" || {
echo "No hay puertos disponibles"
exit 1
}

read -r v_rtp a_rtp  <<< "$ports"


mpid="$(shuf -i 100000000-999999999 -n 1)"

sid="$(janus_create_session)"
hid="$(janus_attach_streaming "$sid")"

janus_create_mountpoint "$sid" "$hid" "$mpid" "$v_rtp" "$a_rtp" "$company" "$unit" "$cam"

echo "$v_rtp" >> "$POOL_DB"
echo "$a_rtp" >> "$POOL_DB"

echo "${mpid}|${v_rtp}|${a_rtp}|${company}|${unit}|${cam}" >> "$STREAMS_DB"

echo "${stream_key}|${mpid}|${v_rtp}|${a_rtp}" >> "$STREAM_KEY_DB"

flock -u 9

redis_publish_ports "$mpid" "$v_rtp" "$a_rtp"

echo ""
echo "Stream creado"
echo "Stream ID: $mpid"
echo "Video RTP port: $v_rtp"
echo "Audio RTP port: $a_rtp"
echo ""
echo "Envía RTP a esos puertos desde tu encoder"
echo "Para borrar: $0 stop $mpid"

}


# * Detiene un stream existente

# Pasos:

# 1. Busca el stream en `streams.db`
# 2. Obtiene sus puertos
# 3. Lo elimina en Janus
# 4. Libera puertos en `pool.db`
# 5. Borra registros de:

#    * `streams.db`
#    * `stream_keys.db`

stop_stream() {

mpid="${1:-}"

[ -n "$mpid" ] || {
echo "Uso: $0 stop <id>"
exit 1
}

line="$(grep "^$mpid|" "$STREAMS_DB" || true)"

[ -n "$line" ] || {
echo "No existe stream"
exit 1
}

IFS="|" read -r _ v_rtp a_rtp company unit cam <<< "$line"


janus_destroy_mountpoint_by_id "$mpid"

sed -i "/^$v_rtp$/d" "$POOL_DB"
sed -i "/^$a_rtp$/d" "$POOL_DB"

sed -i "/^$mpid|/d" "$STREAMS_DB"

sed -i "/|$mpid|/d" "$STREAM_KEY_DB"

echo "Stream $mpid eliminado"

}

# * Muestra todos los streams activos
# * Lee `streams.db` y los imprime formateados
# * Si no hay streams → lo indica

list_streams() {

if [ ! -s "$STREAMS_DB" ]; then
echo "No hay streams activos"
exit 0
fi

echo "id | video_rtp audio_rtp company unit"
echo "--------------------------------------------"

awk -F'|' '{printf "%s | %s %s %s %s %s\n",$1,$2,$3,$4,$5,$6}' "$STREAMS_DB"

}