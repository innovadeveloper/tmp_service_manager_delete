#!/usr/bin/env python3
"""
Dataclass - Ejemplos avanzados con inheritance, slots, y campos computados
"""
from dataclasses import dataclass, field, fields, replace, InitVar
from typing import ClassVar, List, Optional, Dict, Any, Union
from datetime import datetime, date
from enum import Enum
import json
from abc import ABC, abstractmethod

class Status(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"
    SUSPENDED = "suspended"

@dataclass
class BaseEntity:
    """Clase base con campos comunes"""
    id: str
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    version: int = field(default=1, init=False)
    
    def update(self):
        """Actualizar timestamp y versión"""
        self.updated_at = datetime.now()
        self.version += 1

@dataclass(slots=True)  # Usar slots para mejor performance
class User(BaseEntity):
    """Usuario con slots para optimización de memoria"""
    username: str
    email: str
    full_name: str
    status: Status = Status.ACTIVE
    last_login: Optional[datetime] = None
    failed_logins: int = field(default=0, init=False)
    
    # Variable de clase
    MAX_FAILED_LOGINS: ClassVar[int] = 3
    
    def login_success(self):
        """Registrar login exitoso"""
        self.last_login = datetime.now()
        self.failed_logins = 0
        self.update()
    
    def login_failure(self):
        """Registrar login fallido"""
        self.failed_logins += 1
        if self.failed_logins >= self.MAX_FAILED_LOGINS:
            self.status = Status.SUSPENDED
        self.update()
    
    @property
    def is_locked(self) -> bool:
        """Verificar si el usuario está bloqueado"""
        return self.status == Status.SUSPENDED

@dataclass
class DatabaseConfig:
    """Configuración de base de datos con InitVar"""
    host: str
    port: int
    username: str
    password: InitVar[str]  # No se almacena como atributo
    database: str
    ssl: bool = False
    connection_string: str = field(init=False)  # Se calcula en __post_init__
    
    def __post_init__(self, password: str):
        """Construir connection string sin almacenar password"""
        ssl_mode = "?sslmode=require" if self.ssl else ""
        self.connection_string = f"postgresql://{self.username}:{password}@{self.host}:{self.port}/{self.database}{ssl_mode}"

@dataclass
class APIResponse:
    """Respuesta de API con campos computados"""
    data: Any
    timestamp: datetime = field(default_factory=datetime.now)
    success: bool = field(init=False)
    message: str = field(default="", init=False)
    metadata: Dict[str, Any] = field(default_factory=dict, init=False)
    
    def __post_init__(self):
        """Calcular campos derivados"""
        self.success = self.data is not None
        self.message = "Success" if self.success else "No data"
        self.metadata = {
            "response_time": self.timestamp.isoformat(),
            "data_type": type(self.data).__name__,
            "data_size": len(str(self.data)) if self.data else 0
        }

@dataclass
class Cache:
    """Cache con expiración automática"""
    ttl_seconds: int = 300
    _storage: Dict[str, Any] = field(default_factory=dict, init=False, repr=False)
    _timestamps: Dict[str, datetime] = field(default_factory=dict, init=False, repr=False)
    
    def set(self, key: str, value: Any) -> None:
        """Almacenar valor en cache"""
        self._storage[key] = value
        self._timestamps[key] = datetime.now()
        self._cleanup_expired()
    
    def get(self, key: str, default: Any = None) -> Any:
        """Obtener valor del cache"""
        if not self._is_valid(key):
            return default
        return self._storage.get(key, default)
    
    def _is_valid(self, key: str) -> bool:
        """Verificar si una clave no ha expirado"""
        if key not in self._timestamps:
            return False
        
        age = (datetime.now() - self._timestamps[key]).total_seconds()
        return age <= self.ttl_seconds
    
    def _cleanup_expired(self) -> None:
        """Limpiar entradas expiradas"""
        expired_keys = [
            key for key in self._timestamps
            if not self._is_valid(key)
        ]
        
        for key in expired_keys:
            self._storage.pop(key, None)
            self._timestamps.pop(key, None)
    
    @property
    def size(self) -> int:
        """Tamaño actual del cache"""
        self._cleanup_expired()
        return len(self._storage)

@dataclass
class Event:
    """Evento del sistema"""
    name: str
    data: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    source: str = "system"
    
    def to_json(self) -> str:
        """Serializar evento a JSON"""
        return json.dumps({
            "name": self.name,
            "data": self.data,
            "timestamp": self.timestamp.isoformat(),
            "source": self.source
        })
    
    @classmethod
    def from_json(cls, json_str: str) -> 'Event':
        """Deserializar evento desde JSON"""
        data = json.loads(json_str)
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)

@dataclass
class EventLog:
    """Log de eventos con funcionalidad de búsqueda"""
    events: List[Event] = field(default_factory=list)
    max_size: int = 1000
    
    def add_event(self, event: Event) -> None:
        """Agregar evento al log"""
        self.events.append(event)
        
        # Mantener tamaño máximo (FIFO)
        if len(self.events) > self.max_size:
            self.events = self.events[-self.max_size:]
    
    def find_events(
        self,
        name_pattern: Optional[str] = None,
        source: Optional[str] = None,
        since: Optional[datetime] = None
    ) -> List[Event]:
        """Buscar eventos con filtros"""
        filtered = self.events
        
        if name_pattern:
            filtered = [e for e in filtered if name_pattern.lower() in e.name.lower()]
        
        if source:
            filtered = [e for e in filtered if e.source == source]
        
        if since:
            filtered = [e for e in filtered if e.timestamp >= since]
        
        return filtered
    
    def get_stats(self) -> Dict[str, Any]:
        """Obtener estadísticas del log"""
        if not self.events:
            return {"total": 0}
        
        sources = {}
        event_types = {}
        
        for event in self.events:
            sources[event.source] = sources.get(event.source, 0) + 1
            event_types[event.name] = event_types.get(event.name, 0) + 1
        
        return {
            "total": len(self.events),
            "sources": sources,
            "event_types": event_types,
            "first_event": self.events[0].timestamp,
            "last_event": self.events[-1].timestamp
        }

def demonstrate_inheritance():
    """Demostrar herencia en dataclasses"""
    print("=== HERENCIA EN DATACLASS ===")
    
    user = User(
        id="user_001",
        username="alice_wonder",
        email="alice@example.com",
        full_name="Alice Wonderland"
    )
    
    print(f"Usuario creado: {user.username}")
    print(f"Estado: {user.status}")
    print(f"Creado: {user.created_at}")
    print(f"Versión: {user.version}")
    
    # Simular login fallido
    user.login_failure()
    user.login_failure()
    user.login_failure()
    
    print(f"Después de 3 fallos - Bloqueado: {user.is_locked}")
    print(f"Estado: {user.status}")

def demonstrate_initvar():
    """Demostrar uso de InitVar"""
    print("\n=== USO DE InitVar ===")
    
    db_config = DatabaseConfig(
        host="localhost",
        port=5432,
        username="admin",
        password="secret123",
        database="myapp",
        ssl=True
    )
    
    print(f"Config: {db_config}")
    print(f"Connection string: {db_config.connection_string}")
    
    # El password no se almacena
    print(f"Campos disponibles: {[f.name for f in fields(db_config)]}")

def demonstrate_computed_fields():
    """Demostrar campos computados"""
    print("\n=== CAMPOS COMPUTADOS ===")
    
    # Respuesta exitosa
    response = APIResponse(data={"users": [1, 2, 3]})
    print(f"Respuesta exitosa: {response.success}")
    print(f"Mensaje: {response.message}")
    print(f"Metadata: {response.metadata}")
    
    # Respuesta sin datos
    empty_response = APIResponse(data=None)
    print(f"\nRespuesta vacía: {empty_response.success}")
    print(f"Mensaje: {empty_response.message}")

def demonstrate_cache():
    """Demostrar cache con expiración"""
    print("\n=== CACHE CON EXPIRACIÓN ===")
    
    cache = Cache(ttl_seconds=2)
    
    # Agregar datos
    cache.set("user:1", {"name": "Alice", "age": 30})
    cache.set("user:2", {"name": "Bob", "age": 25})
    
    print(f"Cache size: {cache.size}")
    print(f"Usuario 1: {cache.get('user:1')}")
    
    # Esperar un momento y verificar expiración
    import time
    print("\nEsperando 3 segundos...")
    time.sleep(3)
    
    print(f"Después de expiración - Cache size: {cache.size}")
    print(f"Usuario 1: {cache.get('user:1', 'No encontrado')}")

def demonstrate_event_system():
    """Demostrar sistema de eventos"""
    print("\n=== SISTEMA DE EVENTOS ===")
    
    event_log = EventLog(max_size=5)
    
    # Crear y agregar eventos
    events = [
        Event("user.login", {"user_id": "alice", "ip": "192.168.1.1"}, source="auth"),
        Event("user.logout", {"user_id": "alice"}, source="auth"),
        Event("order.created", {"order_id": "12345", "amount": 99.99}, source="shop"),
        Event("user.login", {"user_id": "bob", "ip": "10.0.0.1"}, source="auth"),
        Event("system.backup", {"files": 1500}, source="system")
    ]
    
    for event in events:
        event_log.add_event(event)
    
    # Mostrar estadísticas
    stats = event_log.get_stats()
    print(f"Estadísticas del log:")
    print(f"  Total eventos: {stats['total']}")
    print(f"  Fuentes: {stats['sources']}")
    print(f"  Tipos: {stats['event_types']}")
    
    # Buscar eventos
    auth_events = event_log.find_events(source="auth")
    print(f"\nEventos de autenticación: {len(auth_events)}")
    
    login_events = event_log.find_events(name_pattern="login")
    print(f"Eventos de login: {len(login_events)}")
    
    # Serialización
    first_event = events[0]
    json_str = first_event.to_json()
    restored_event = Event.from_json(json_str)
    print(f"\nEvento original: {first_event}")
    print(f"Evento restaurado: {restored_event}")

def demonstrate_replace():
    """Demostrar función replace()"""
    print("\n=== FUNCIÓN REPLACE ===")
    
    user = User(
        id="user_001",
        username="alice",
        email="alice@old-domain.com",
        full_name="Alice Smith"
    )
    
    print(f"Usuario original: {user.email}")
    
    # Crear copia con cambios usando replace()
    updated_user = replace(user, email="alice@new-domain.com", status=Status.PENDING)
    
    print(f"Usuario actualizado: {updated_user.email}")
    print(f"Estado: {updated_user.status}")
    print(f"ID se mantiene: {user.id == updated_user.id}")

if __name__ == "__main__":
    demonstrate_inheritance()
    demonstrate_initvar()
    demonstrate_computed_fields()
    demonstrate_cache()
    demonstrate_event_system()
    demonstrate_replace()