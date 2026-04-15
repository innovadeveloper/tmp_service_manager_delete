#!/usr/bin/env python3
"""
FileLock - Ejemplos básicos de bloqueo de archivos para sincronización
"""
import time
import os
import json
import threading
from pathlib import Path
from filelock import FileLock, Timeout
from datetime import datetime
from typing import Dict, Any, Optional

def basic_file_lock_example():
    """Ejemplo básico de uso de FileLock"""
    print("=== EJEMPLO BÁSICO DE FILELOCK ===")
    
    lock_file = "/tmp/my_process.lock"
    lock = FileLock(lock_file)
    
    try:
        # Intentar adquirir el lock con timeout
        with lock.acquire(timeout=5):
            print("🔒 Lock adquirido")
            print("Ejecutando operación crítica...")
            time.sleep(4)
            print("Operación completada")
    except Timeout:
        print("No se pudo adquirir el lock - otro proceso lo está usando")
    
    print(f"🔓 Lock liberado")

def shared_resource_example():
    """Ejemplo de recurso compartido protegido por FileLock"""
    print("\n=== RECURSO COMPARTIDO CON FILELOCK ===")
    
    data_file = "/tmp/shared_counter.json"
    lock_file = "/tmp/shared_counter.lock"
    
    def read_counter() -> int:
        """Leer contador del archivo compartido"""
        try:
            with open(data_file, 'r') as f:
                data = json.load(f)
                return data.get('counter', 0)
        except FileNotFoundError:
            return 0
    
    def write_counter(value: int):
        """Escribir contador al archivo compartido"""
        with open(data_file, 'w') as f:
            json.dump({
                'counter': value,
                'last_update': datetime.now().isoformat(),
                'process_id': os.getpid()
            }, f, indent=2)
    
    def increment_counter(worker_id: str, increments: int = 5):
        """Incrementar contador de forma segura"""
        lock = FileLock(lock_file)
        
        for i in range(increments):
            try:
                with lock.acquire(timeout=10):
                    current = read_counter()
                    print(f"🔄 Worker {worker_id}: Contador actual = {current}")
                    
                    # Simular procesamiento
                    time.sleep(0.1)
                    
                    new_value = current + 1
                    write_counter(new_value)
                    print(f"✅ Worker {worker_id}: Contador actualizado a {new_value}")
                    
            except Timeout:
                print(f"❌ Worker {worker_id}: Timeout esperando el lock")
                break
            
            # Pequeña pausa entre incrementos
            time.sleep(0.05)
    
    # Resetear contador
    write_counter(0)
    initial_value = read_counter()
    print(f"Valor inicial del contador: {initial_value}")
    
    # Crear múltiples threads que incrementan el contador
    threads = []
    for i in range(3):
        t = threading.Thread(target=increment_counter, args=(f"T{i+1}", 3))
        threads.append(t)
        t.start()
    
    # Esperar a que terminen todos los threads
    for t in threads:
        t.join()
    
    final_value = read_counter()
    print(f"\n🎯 Valor final del contador: {final_value}")
    print(f"✅ Esperado: 9, Obtenido: {final_value}")

class SafeConfigManager:
    """Gestor de configuración thread-safe usando FileLock"""
    
    def __init__(self, config_file: str):
        self.config_file = Path(config_file)
        self.lock_file = Path(f"{config_file}.lock")
        self.lock = FileLock(str(self.lock_file))
        self._ensure_config_exists()
    
    def _ensure_config_exists(self):
        """Crear archivo de configuración si no existe"""
        if not self.config_file.exists():
            self.config_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_file, 'w') as f:
                json.dump({}, f)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Obtener valor de configuración de forma segura"""
        with self.lock:
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    return config.get(key, default)
            except (FileNotFoundError, json.JSONDecodeError):
                return default
    
    def set(self, key: str, value: Any) -> None:
        """Establecer valor de configuración de forma segura"""
        with self.lock:
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                config = {}
            
            config[key] = value
            config['last_modified'] = datetime.now().isoformat()
            
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
    
    def update(self, updates: Dict[str, Any]) -> None:
        """Actualizar múltiples valores de forma atómica"""
        with self.lock:
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                config = {}
            
            config.update(updates)
            config['last_modified'] = datetime.now().isoformat()
            
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
    
    def delete(self, key: str) -> bool:
        """Eliminar clave de configuración"""
        with self.lock:
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                return False
            
            if key in config:
                del config[key]
                config['last_modified'] = datetime.now().isoformat()
                
                with open(self.config_file, 'w') as f:
                    json.dump(config, f, indent=2)
                return True
            
            return False
    
    def get_all(self) -> Dict[str, Any]:
        """Obtener toda la configuración"""
        with self.lock:
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                return {}

def config_manager_example():
    """Ejemplo de gestor de configuración thread-safe"""
    print("\n=== GESTOR DE CONFIGURACIÓN THREAD-SAFE ===")
    
    config_manager = SafeConfigManager("/tmp/app_config.json")
    
    # Configurar valores iniciales
    config_manager.set("app_name", "Mi Aplicación")
    config_manager.set("version", "1.0.0")
    config_manager.set("debug", True)
    
    print(f"App name: {config_manager.get('app_name')}")
    print(f"Version: {config_manager.get('version')}")
    print(f"Debug: {config_manager.get('debug')}")
    
    # Actualización masiva
    updates = {
        "database_url": "postgresql://localhost:5432/myapp",
        "redis_url": "redis://localhost:6379/0",
        "max_workers": 4
    }
    config_manager.update(updates)
    
    # Mostrar toda la configuración
    all_config = config_manager.get_all()
    print(f"\nConfiguración completa:")
    print(json.dumps(all_config, indent=2))
    
    # Simular acceso concurrente
    def worker_config_update(worker_id: str):
        """Worker que actualiza configuración"""
        for i in range(3):
            key = f"worker_{worker_id}_counter"
            current = config_manager.get(key, 0)
            config_manager.set(key, current + 1)
            print(f"🔄 Worker {worker_id}: {key} = {current + 1}")
            time.sleep(0.1)
    
    print(f"\n🚀 Iniciando workers concurrentes...")
    threads = []
    for i in range(3):
        t = threading.Thread(target=worker_config_update, args=(f"W{i+1}",))
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join()
    
    print(f"\n📊 Configuración final:")
    final_config = config_manager.get_all()
    for key, value in final_config.items():
        if key.startswith('worker_'):
            print(f"  {key}: {value}")

class ProcessLockManager:
    """Gestor de locks para prevenir múltiples instancias de procesos"""
    
    def __init__(self, process_name: str, lock_dir: str = "/tmp"):
        self.process_name = process_name
        self.lock_file = Path(lock_dir) / f"{process_name}.pid"
        self.lock = FileLock(str(self.lock_file) + ".lock")
    
    def acquire_exclusive_lock(self, timeout: int = 0) -> bool:
        """Adquirir lock exclusivo para el proceso"""
        try:
            with self.lock.acquire(timeout=timeout):
                # Verificar si ya hay otro proceso corriendo
                if self.lock_file.exists():
                    with open(self.lock_file, 'r') as f:
                        existing_pid = f.read().strip()
                    
                    # Verificar si el PID aún está activo
                    try:
                        os.kill(int(existing_pid), 0)  # Signal 0 no mata, solo verifica
                        print(f"❌ Proceso {self.process_name} ya está corriendo (PID: {existing_pid})")
                        return False
                    except (OSError, ValueError):
                        # El proceso no existe, limpiar archivo de lock
                        print(f"🧹 Limpiando lock obsoleto (PID: {existing_pid})")
                        self.lock_file.unlink()
                
                # Escribir nuestro PID
                current_pid = os.getpid()
                with open(self.lock_file, 'w') as f:
                    f.write(str(current_pid))
                
                print(f"🔒 Lock adquirido para {self.process_name} (PID: {current_pid})")
                return True
                
        except Timeout:
            print(f"❌ Timeout adquiriendo lock para {self.process_name}")
            return False
    
    def release_lock(self):
        """Liberar lock del proceso"""
        if self.lock_file.exists():
            try:
                self.lock_file.unlink()
                print(f"🔓 Lock liberado para {self.process_name}")
            except FileNotFoundError:
                pass

def process_lock_example():
    """Ejemplo de prevención de múltiples instancias"""
    print("\n=== PREVENCIÓN DE MÚLTIPLES INSTANCIAS ===")
    
    process_manager = ProcessLockManager("my_unique_service")
    
    if process_manager.acquire_exclusive_lock(timeout=1):
        try:
            print("🚀 Proceso iniciado exitosamente")
            print("⏳ Simulando trabajo del proceso...")
            
            # Simular trabajo del proceso
            for i in range(5):
                print(f"  Trabajando... {i+1}/5")
                time.sleep(0.5)
            
            print("✅ Trabajo completado")
            
        finally:
            process_manager.release_lock()
    else:
        print("🛑 No se pudo iniciar el proceso - otra instancia está corriendo")

if __name__ == "__main__":
    basic_file_lock_example()
    # shared_resource_example()
    # config_manager_example()
    # process_lock_example()
    
    # Limpiar archivos temporales
    # import glob
    # temp_files = glob.glob("/tmp/my_process.lock*") + \
    #              glob.glob("/tmp/shared_counter.*") + \
    #              glob.glob("/tmp/app_config.json*") + \
    #              glob.glob("/tmp/my_unique_service.*")
    
    # for file in temp_files:
    #     try:
    #         os.unlink(file)
    #     except FileNotFoundError:
    #         pass
    
    # print(f"\n🧹 Archivos temporales limpiados")