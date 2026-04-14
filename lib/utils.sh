# * Verifica que un comando exista en el sistema (curl, awk, etc.)
# * Si no está instalado, detiene el script con error
# * Evita fallos en ejecución por dependencias faltantes
need() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "Falta comando: $1"
    exit 1
  }
}

# * Comprueba si un puerto ya está en uso dentro del archivo `pool.db`
# * Si el puerto está ocupado → retorna error (1)
# * Si está libre → retorna éxito (0)
json_get_num() {
  local json="$1"
  echo "$json" | tr -d '\n' | sed -n 's/.*"id":[[:space:]]*\([0-9]\+\).*/\1/p' | head -n1
}