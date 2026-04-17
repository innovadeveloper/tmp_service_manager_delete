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
            print(" Lock adquirido")
            print("Ejecutando operación crítica...")
            time.sleep(4)
            print("Operación completada")
    except Timeout:
        print("No se pudo adquirir el lock - otro proceso lo está usando")
    
    print(f" Lock liberado")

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
                    print(f" Worker {worker_id}: Contador actual = {current}")
                    
                    # Simular procesamiento
                    time.sleep(0.1)
                    
                    new_value = current + 1
                    write_counter(new_value)
                    print(f" Worker {worker_id}: Contador actualizado a {new_value}")
                    
            except Timeout:
                print(f"X Worker {worker_id}: Timeout esperando el lock")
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
    print(f"\n Valor final del contador: {final_value}")
    print(f" Esperado: 9, Obtenido: {final_value}")


if __name__ == "__main__":
    # basic_file_lock_example()
    shared_resource_example()
    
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
    
    # print(f"\n Archivos temporales limpiados")