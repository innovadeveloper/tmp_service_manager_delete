#!/usr/bin/env python3
"""
FileLock - Ejemplos avanzados con patrones de sincronización complejos
"""
import time
import os
import json
import signal
import threading
import multiprocessing
from pathlib import Path
from filelock import FileLock, Timeout
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable
from contextlib import contextmanager
from queue import Queue, Empty
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(message)s')
logger = logging.getLogger(__name__)

class DistributedTaskQueue:
    """Cola de tareas distribuida usando FileLock"""
    
    def __init__(self, queue_dir: str = "/tmp/task_queue"):
        self.queue_dir = Path(queue_dir)
        self.queue_dir.mkdir(exist_ok=True)
        self.lock_file = self.queue_dir / "queue.lock"
        self.tasks_file = self.queue_dir / "tasks.json"
        self.lock = FileLock(str(self.lock_file))
        self._ensure_queue_exists()
    
    def _ensure_queue_exists(self):
        """Asegurar que el archivo de cola existe"""
        if not self.tasks_file.exists():
            with self.lock:
                if not self.tasks_file.exists():
                    self._write_tasks([])
    
    def _read_tasks(self) -> List[Dict]:
        """Leer tareas del archivo"""
        try:
            with open(self.tasks_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _write_tasks(self, tasks: List[Dict]):
        """Escribir tareas al archivo"""
        with open(self.tasks_file, 'w') as f:
            json.dump(tasks, f, indent=2, default=str)
    
    def enqueue(self, task_id: str, task_data: Dict, priority: int = 0) -> bool:
        """Agregar tarea a la cola"""
        task = {
            "id": task_id,
            "data": task_data,
            "priority": priority,
            "created_at": datetime.now().isoformat(),
            "status": "pending",
            "worker_id": None,
            "started_at": None,
            "completed_at": None
        }
        
        try:
            with self.lock.acquire(timeout=5):
                tasks = self._read_tasks()
                tasks.append(task)
                # Ordenar por prioridad (mayor prioridad primero)
                tasks.sort(key=lambda x: x["priority"], reverse=True)
                self._write_tasks(tasks)
                logger.info(f"📥 Tarea encolada: {task_id} (prioridad: {priority})")
                return True
        except Timeout:
            logger.error(f"❌ Timeout encolando tarea: {task_id}")
            return False
    
    def dequeue(self, worker_id: str, timeout: int = 5) -> Optional[Dict]:
        """Tomar tarea de la cola para procesamiento"""
        try:
            with self.lock.acquire(timeout=timeout):
                tasks = self._read_tasks()
                
                # Buscar primera tarea pendiente
                for i, task in enumerate(tasks):
                    if task["status"] == "pending":
                        # Marcar como en progreso
                        task["status"] = "processing"
                        task["worker_id"] = worker_id
                        task["started_at"] = datetime.now().isoformat()
                        
                        self._write_tasks(tasks)
                        logger.info(f"📤 Tarea tomada por {worker_id}: {task['id']}")
                        return task
                
                return None
        except Timeout:
            logger.error(f"❌ Timeout tomando tarea para {worker_id}")
            return None
    
    def complete_task(self, task_id: str, worker_id: str, result: Dict = None) -> bool:
        """Marcar tarea como completada"""
        try:
            with self.lock.acquire(timeout=5):
                tasks = self._read_tasks()
                
                for task in tasks:
                    if task["id"] == task_id and task["worker_id"] == worker_id:
                        task["status"] = "completed"
                        task["completed_at"] = datetime.now().isoformat()
                        if result:
                            task["result"] = result
                        
                        self._write_tasks(tasks)
                        logger.info(f"✅ Tarea completada: {task_id} por {worker_id}")
                        return True
                
                logger.warning(f"⚠️ Tarea no encontrada o worker incorrecto: {task_id}")
                return False
        except Timeout:
            logger.error(f"❌ Timeout completando tarea: {task_id}")
            return False
    
    def get_status(self) -> Dict:
        """Obtener estado de la cola"""
        try:
            with self.lock.acquire(timeout=2):
                tasks = self._read_tasks()
                
                status = {
                    "total": len(tasks),
                    "pending": len([t for t in tasks if t["status"] == "pending"]),
                    "processing": len([t for t in tasks if t["status"] == "processing"]),
                    "completed": len([t for t in tasks if t["status"] == "completed"]),
                }
                return status
        except Timeout:
            return {"error": "Timeout getting status"}

class WorkerPool:
    """Pool de workers para procesar tareas distribuidas"""
    
    def __init__(self, pool_size: int, task_queue: DistributedTaskQueue):
        self.pool_size = pool_size
        self.task_queue = task_queue
        self.workers: List[multiprocessing.Process] = []
        self.shutdown_event = multiprocessing.Event()
    
    def start(self):
        """Iniciar pool de workers"""
        logger.info(f"🚀 Iniciando pool de {self.pool_size} workers")
        
        for i in range(self.pool_size):
            worker = multiprocessing.Process(
                target=self._worker_loop,
                args=(f"worker_{i+1}", self.shutdown_event)
            )
            worker.start()
            self.workers.append(worker)
    
    def stop(self, timeout: int = 10):
        """Parar pool de workers"""
        logger.info("🛑 Parando workers...")
        self.shutdown_event.set()
        
        for worker in self.workers:
            worker.join(timeout=timeout)
            if worker.is_alive():
                logger.warning(f"⚠️ Forzando terminación de worker {worker.pid}")
                worker.terminate()
                worker.join()
    
    def _worker_loop(self, worker_id: str, shutdown_event: multiprocessing.Event):
        """Loop principal del worker"""
        logger.info(f"👷 Worker {worker_id} iniciado (PID: {os.getpid()})")
        
        while not shutdown_event.is_set():
            try:
                # Intentar tomar tarea
                task = self.task_queue.dequeue(worker_id, timeout=1)
                
                if task:
                    # Procesar tarea
                    result = self._process_task(task, worker_id)
                    
                    # Marcar como completada
                    self.task_queue.complete_task(
                        task["id"], 
                        worker_id, 
                        result
                    )
                else:
                    # No hay tareas, esperar un poco
                    time.sleep(0.5)
                    
            except Exception as e:
                logger.error(f"❌ Error en worker {worker_id}: {e}")
                time.sleep(1)
        
        logger.info(f"👋 Worker {worker_id} terminado")
    
    def _process_task(self, task: Dict, worker_id: str) -> Dict:
        """Procesar una tarea específica"""
        task_type = task["data"].get("type", "unknown")
        
        logger.info(f"⚙️ {worker_id} procesando tarea {task['id']} tipo '{task_type}'")
        
        # Simular diferentes tipos de tareas
        if task_type == "compute":
            # Tarea de cómputo intensivo
            duration = task["data"].get("duration", 2)
            time.sleep(duration)
            result = {"computed_value": 42 * duration}
            
        elif task_type == "file_process":
            # Tarea de procesamiento de archivos
            filename = task["data"].get("filename", "unknown")
            time.sleep(1)  # Simular procesamiento
            result = {"processed_file": filename, "lines": 1000}
            
        elif task_type == "api_call":
            # Tarea de llamada a API
            endpoint = task["data"].get("endpoint", "/unknown")
            time.sleep(0.5)  # Simular llamada HTTP
            result = {"status": 200, "endpoint": endpoint}
            
        else:
            # Tarea genérica
            time.sleep(1)
            result = {"message": "Tarea procesada"}
        
        return result

class LeaderElection:
    """Elección de líder distribuido usando FileLock"""
    
    def __init__(self, node_id: str, election_dir: str = "/tmp/leader_election"):
        self.node_id = node_id
        self.election_dir = Path(election_dir)
        self.election_dir.mkdir(exist_ok=True)
        self.leader_file = self.election_dir / "leader.json"
        self.heartbeat_file = self.election_dir / f"{node_id}.heartbeat"
        self.lock = FileLock(str(self.election_dir / "election.lock"))
        self.is_leader = False
        self.heartbeat_thread = None
        self.shutdown_event = threading.Event()
    
    def start_election(self) -> bool:
        """Iniciar proceso de elección"""
        logger.info(f"🗳️ {self.node_id} iniciando elección de líder")
        
        try:
            with self.lock.acquire(timeout=5):
                current_leader = self._get_current_leader()
                
                if current_leader:
                    # Verificar si el líder actual está vivo
                    if self._is_leader_alive(current_leader):
                        logger.info(f"👑 Líder actual: {current_leader['node_id']}")
                        return False
                    else:
                        logger.info(f"💀 Líder {current_leader['node_id']} no responde")
                
                # Convertirse en líder
                self._become_leader()
                return True
                
        except Timeout:
            logger.error(f"❌ {self.node_id} timeout en elección")
            return False
    
    def _get_current_leader(self) -> Optional[Dict]:
        """Obtener información del líder actual"""
        try:
            with open(self.leader_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return None
    
    def _is_leader_alive(self, leader_info: Dict) -> bool:
        """Verificar si el líder está vivo usando heartbeat"""
        leader_id = leader_info["node_id"]
        heartbeat_file = self.election_dir / f"{leader_id}.heartbeat"
        
        if not heartbeat_file.exists():
            return False
        
        try:
            with open(heartbeat_file, 'r') as f:
                heartbeat_data = json.load(f)
            
            last_heartbeat = datetime.fromisoformat(heartbeat_data["timestamp"])
            heartbeat_age = datetime.now() - last_heartbeat
            
            # Considerar muerto si no hay heartbeat en 10 segundos
            return heartbeat_age < timedelta(seconds=10)
            
        except (FileNotFoundError, json.JSONDecodeError, ValueError):
            return False
    
    def _become_leader(self):
        """Convertirse en líder"""
        leader_info = {
            "node_id": self.node_id,
            "elected_at": datetime.now().isoformat(),
            "pid": os.getpid()
        }
        
        with open(self.leader_file, 'w') as f:
            json.dump(leader_info, f, indent=2)
        
        self.is_leader = True
        self._start_heartbeat()
        logger.info(f"👑 {self.node_id} es ahora el LÍDER")
    
    def _start_heartbeat(self):
        """Iniciar heartbeat thread"""
        if self.heartbeat_thread and self.heartbeat_thread.is_alive():
            return
        
        self.shutdown_event.clear()
        self.heartbeat_thread = threading.Thread(target=self._heartbeat_loop)
        self.heartbeat_thread.start()
    
    def _heartbeat_loop(self):
        """Loop de heartbeat"""
        logger.info(f"💓 {self.node_id} iniciando heartbeat")
        
        while not self.shutdown_event.is_set() and self.is_leader:
            try:
                heartbeat_data = {
                    "node_id": self.node_id,
                    "timestamp": datetime.now().isoformat(),
                    "pid": os.getpid()
                }
                
                with open(self.heartbeat_file, 'w') as f:
                    json.dump(heartbeat_data, f)
                
                time.sleep(2)  # Heartbeat cada 2 segundos
                
            except Exception as e:
                logger.error(f"❌ Error en heartbeat: {e}")
                break
        
        logger.info(f"💔 {self.node_id} heartbeat terminado")
    
    def step_down(self):
        """Renunciar al liderazgo"""
        if not self.is_leader:
            return
        
        logger.info(f"👋 {self.node_id} renunciando al liderazgo")
        
        self.is_leader = False
        self.shutdown_event.set()
        
        if self.heartbeat_thread:
            self.heartbeat_thread.join()
        
        # Limpiar archivos
        try:
            self.leader_file.unlink()
            self.heartbeat_file.unlink()
        except FileNotFoundError:
            pass

def demo_distributed_task_queue():
    """Demo de cola de tareas distribuida"""
    print("=== COLA DE TAREAS DISTRIBUIDA ===")
    
    # Crear cola de tareas
    task_queue = DistributedTaskQueue("/tmp/demo_task_queue")
    
    # Agregar tareas
    tasks = [
        ("task_1", {"type": "compute", "duration": 2}, 1),
        ("task_2", {"type": "file_process", "filename": "data.csv"}, 3),
        ("task_3", {"type": "api_call", "endpoint": "/users"}, 2),
        ("task_4", {"type": "compute", "duration": 1}, 1),
        ("task_5", {"type": "file_process", "filename": "logs.txt"}, 2),
    ]
    
    print("📝 Agregando tareas a la cola...")
    for task_id, task_data, priority in tasks:
        task_queue.enqueue(task_id, task_data, priority)
    
    # Mostrar estado inicial
    status = task_queue.get_status()
    print(f"📊 Estado inicial: {status}")
    
    # Crear y iniciar workers
    worker_pool = WorkerPool(2, task_queue)
    worker_pool.start()
    
    # Monitorear progreso
    print("🔍 Monitoreando progreso...")
    for i in range(15):
        status = task_queue.get_status()
        print(f"  t+{i*2}s: {status}")
        
        if status.get("pending", 0) == 0 and status.get("processing", 0) == 0:
            break
        
        time.sleep(2)
    
    # Parar workers
    worker_pool.stop()
    
    final_status = task_queue.get_status()
    print(f"✅ Estado final: {final_status}")

def demo_leader_election():
    """Demo de elección de líder"""
    print("\n=== ELECCIÓN DE LÍDER DISTRIBUIDO ===")
    
    def node_process(node_id: str, duration: int):
        """Proceso de un nodo"""
        election = LeaderElection(node_id, "/tmp/demo_leader_election")
        
        if election.start_election():
            print(f"👑 {node_id} elegido como LÍDER")
            
            # Simular trabajo como líder
            for i in range(duration):
                if election.is_leader:
                    print(f"  👑 {node_id} trabajando como líder... {i+1}/{duration}")
                    time.sleep(1)
                else:
                    break
            
            election.step_down()
        else:
            print(f"👥 {node_id} como seguidor")
            time.sleep(duration)
    
    # Simular múltiples nodos
    processes = []
    
    for i in range(3):
        p = multiprocessing.Process(
            target=node_process,
            args=(f"node_{i+1}", 5)
        )
        processes.append(p)
        p.start()
        time.sleep(0.5)  # Escalonar inicio
    
    # Esperar a que terminen
    for p in processes:
        p.join()
    
    print("🏁 Elección completada")

if __name__ == "__main__":
    demo_distributed_task_queue()
    demo_leader_election()
    
    # Limpiar directorios temporales
    import shutil
    
    temp_dirs = [
        "/tmp/demo_task_queue",
        "/tmp/demo_leader_election"
    ]
    
    for dir_path in temp_dirs:
        try:
            shutil.rmtree(dir_path)
        except FileNotFoundError:
            pass
    
    print("\n🧹 Archivos temporales limpiados")