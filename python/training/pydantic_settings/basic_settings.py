#!/usr/bin/env python3
"""
Pydantic Settings - Configuración básica con validación
"""
import os
from typing import Optional, List
from pydantic import BaseSettings, Field, validator
from enum import Enum

class LogLevel(str, Enum):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"

class DatabaseSettings(BaseSettings):
    """Configuración específica de base de datos"""
    host: str = Field(default="localhost", description="Host de la base de datos")
    port: int = Field(default=5432, ge=1, le=65535, description="Puerto de la base de datos")
    username: str = Field(..., description="Usuario de la base de datos")
    password: str = Field(..., description="Password de la base de datos")
    database_name: str = Field(..., alias="db_name", description="Nombre de la base de datos")
    ssl_mode: bool = Field(default=False, description="Activar SSL")
    
    @property
    def connection_string(self) -> str:
        """Generar string de conexión"""
        ssl = "?sslmode=require" if self.ssl_mode else ""
        return f"postgresql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database_name}{ssl}"
    
    class Config:
        env_prefix = "DB_"
        env_file = ".env"

class RedisSettings(BaseSettings):
    """Configuración de Redis"""
    host: str = "localhost"
    port: int = Field(default=6379, ge=1, le=65535)
    password: Optional[str] = None
    database: int = Field(default=0, ge=0, le=15)
    max_connections: int = Field(default=10, ge=1)
    
    @validator('host')
    def validate_host(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Host no puede estar vacío')
        return v.strip()
    
    class Config:
        env_prefix = "REDIS_"

class AppSettings(BaseSettings):
    """Configuración principal de la aplicación"""
    app_name: str = Field(default="Mi Aplicación", description="Nombre de la aplicación")
    debug: bool = Field(default=False, description="Modo debug")
    log_level: LogLevel = Field(default=LogLevel.INFO, description="Nivel de logging")
    host: str = Field(default="0.0.0.0", description="Host del servidor")
    port: int = Field(default=8000, ge=1, le=65535, description="Puerto del servidor")
    
    # URLs permitidas
    allowed_origins: List[str] = Field(default=["http://localhost:3000"], description="Orígenes CORS permitidos")
    
    # Configuraciones anidadas
    database: DatabaseSettings
    redis: RedisSettings
    
    # Variables de entorno con validación personalizada
    secret_key: str = Field(..., min_length=32, description="Clave secreta para JWT")
    token_expiry: int = Field(default=3600, ge=300, description="Tiempo de expiración del token en segundos")
    
    @validator('secret_key')
    def validate_secret_key(cls, v):
        if 'password' in v.lower() or '123456' in v:
            raise ValueError('Secret key no puede contener palabras comunes o secuencias simples')
        return v
    
    @validator('allowed_origins')
    def validate_origins(cls, v):
        for origin in v:
            if not origin.startswith(('http://', 'https://')):
                raise ValueError(f'Origen {origin} debe empezar con http:// o https://')
        return v
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        
        @classmethod
        def customise_sources(
            cls,
            init_settings,
            env_settings,
            file_secret_settings,
        ):
            # Prioridad: argumentos init > variables de entorno > archivo .env
            return (
                init_settings,
                env_settings,
                file_secret_settings,
            )

def load_settings() -> AppSettings:
    """Cargar configuración con manejo de errores"""
    try:
        return AppSettings()
    except Exception as e:
        print(f"Error cargando configuración: {e}")
        raise

if __name__ == "__main__":
    # Crear archivo .env de ejemplo si no existe
    env_file = ".env"
    if not os.path.exists(env_file):
        with open(env_file, "w") as f:
            f.write("""# Configuración de la aplicación
APP_NAME=Mi App de Prueba
DEBUG=true
LOG_LEVEL=debug
HOST=127.0.0.1
PORT=8080

# Base de datos
DB_HOST=localhost
DB_PORT=5432
DB_USERNAME=user
DB_PASSWORD=password123
DB_NAME=myapp
DB_SSL_MODE=false

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DATABASE=0
REDIS_MAX_CONNECTIONS=20

# Seguridad
SECRET_KEY=mi-super-clave-secreta-muy-larga-y-segura-123456789
TOKEN_EXPIRY=7200

# CORS
ALLOWED_ORIGINS=["http://localhost:3000", "https://myapp.com"]
""")
        print(f"Archivo {env_file} creado con configuración de ejemplo")
    
    # Cargar y mostrar configuración
    try:
        settings = load_settings()
        print("✅ Configuración cargada correctamente:")
        print(f"App: {settings.app_name}")
        print(f"Debug: {settings.debug}")
        print(f"Server: {settings.host}:{settings.port}")
        print(f"DB Connection: {settings.database.connection_string}")
        print(f"Redis: {settings.redis.host}:{settings.redis.port}/{settings.redis.database}")
        print(f"Allowed Origins: {settings.allowed_origins}")
    except Exception as e:
        print(f"❌ Error: {e}")