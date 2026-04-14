
# * Comprueba si un puerto ya está en uso dentro del archivo `pool.db`
# * Si el puerto está ocupado → retorna error (1)
# * Si está libre → retorna éxito (0)

is_free() {
  local p="$1"
  grep -qx "$p" "$POOL_DB" && return 1
  return 0
}

# * Busca **dos puertos consecutivos libres** dentro del rango definido
# * Esto es necesario porque:

#   * 1 puerto = video RTP
#   * 1 puerto = audio RTP
# * Devuelve el par de puertos disponibles

pick_block2() {
  for ((base=RANGE_START; base<=RANGE_END-1; base++)); do
    is_free "$base" || continue
    is_free "$((base+1))" || continue
    echo "$base $((base+1))"
    return 0
  done
  return 1
}
