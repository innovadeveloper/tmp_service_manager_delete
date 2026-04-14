# FileLock - Training Examples

## Qué es FileLock
Librería para sincronización de procesos usando bloqueo de archivos a nivel del sistema operativo. Permite coordinar el acceso a recursos compartidos entre múltiples procesos o threads.

## Ejemplos incluidos

### 1. `basic_filelock.py`
- Uso básico de `FileLock` con timeout
- Protección de recursos compartidos (contadores, archivos)
- Gestor de configuración thread-safe
- Prevención de múltiples instancias de procesos

**Ejecutar:**
```bash
python basic_filelock.py
```

### 2. `advanced_filelock.py`
- Cola de tareas distribuida entre procesos
- Pool de workers con multiprocessing
- Sistema de elección de líder distribuido
- Heartbeat y detección de fallos
- Coordinación compleja entre nodos

**Ejecutar:**
```bash
python advanced_filelock.py
```

## Conceptos clave

### Bloqueo básico
```python
from filelock import FileLock

lock = FileLock("my_process.lock")
with lock:
    # Código crítico protegido
    pass
```

### Con timeout
```python
from filelock import Timeout

try:
    with lock.acquire(timeout=10):
        # Operación crítica
        pass
except Timeout:
    print("No se pudo adquirir el lock")
```

### Casos de uso comunes

#### 1. **Recursos compartidos**
- Archivos de configuración
- Contadores globales
- Logs compartidos
- Caches de aplicación

#### 2. **Coordinación de procesos**
- Una sola instancia por aplicación
- Procesamiento de colas
- Backup/sincronización
- Tareas programadas

#### 3. **Sistemas distribuidos**
- Elección de líder
- Coordinación de workers
- Particionamiento de trabajo
- Failover automático

### Mejores prácticas

1. **Usar timeouts**: Evitar bloqueos indefinidos
2. **Locks específicos**: Un lock por recurso
3. **Cleanup automático**: Usar context managers
4. **Heartbeat**: Para detección de fallos
5. **Paths absolutos**: Evitar problemas de directorio

### Limitaciones
- Solo funciona en el mismo sistema de archivos
- No es adecuado para sistemas distribuidos reales
- Performance limitada por I/O de archivos
- Puede dejar archivos huérfanos si el proceso falla abruptamente

### Alternativas para casos complejos
- **Redis**: Para sistemas distribuidos
- **ZooKeeper**: Coordinación avanzada
- **etcd**: Key-value distribuido
- **Consul**: Service mesh y coordinación
- **Database locks**: Para transacciones ACID