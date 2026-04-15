#!/usr/bin/env python3
"""
Pydantic Settings - Configuración avanzada con múltiples fuentes
"""
import json
from typing import Dict, Any, Optional, Union
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field, validator, root_validator, ConfigDict
# from pydantic.env_settings import SettingsSourceCallable

class CloudProviderSettings(BaseSettings):
    """Configuración específica del proveedor de nube"""
    provider: str = Field(..., description="Proveedor: aws, gcp, azure")
    region: str = Field(..., description="Región del proveedor")
    credentials: Dict[str, str] = Field(default_factory=dict, description="Credenciales")
    
    @validator('provider')
    def validate_provider(cls, v):
        allowed = ['aws', 'gcp', 'azure']
        if v.lower() not in allowed:
            raise ValueError(f'Proveedor debe ser uno de: {allowed}')
        return v.lower()

class MonitoringSettings(BaseSettings):
    """Configuración de monitoreo"""
    enabled: bool = Field(default=True, description="Activar monitoreo")
    metrics_endpoint: str = Field(default="/metrics", description="Endpoint de métricas")
    health_endpoint: str = Field(default="/health", description="Endpoint de health check")
    
    # Configuración de Prometheus
    prometheus_enabled: bool = Field(default=False, description="Activar Prometheus")
    prometheus_port: int = Field(default=9090, ge=1, le=65535)
    
    # Configuración de logging
    log_format: str = Field(default="json", description="Formato de logs: json, text")
    log_rotation: bool = Field(default=True, description="Rotación de logs")
    max_log_size: str = Field(default="100MB", description="Tamaño máximo de logs")
    
    @validator('log_format')
    def validate_log_format(cls, v):
        if v not in ['json', 'text']:
            raise ValueError('log_format debe ser json o text')
        return v

class AdvancedAppSettings(BaseSettings):
    """Configuración avanzada con múltiples fuentes y validaciones"""
    
    model_config = ConfigDict(env_prefix="APP_", env_file=".env", extra="ignore", env_nested_delimiter = "__", skip_on_failure=True)
    # Configuración básica
    service_name: str = Field(..., description="Nombre del servicio")
    version: str = Field(default="1.0.0", description="Versión del servicio")
    environment: str = Field(default="development", description="Entorno: dev, staging, prod")
    
    # Configuraciones anidadas
    cloud: CloudProviderSettings
    monitoring: MonitoringSettings
    
    # Configuración de workers
    worker_count: int = Field(default=1, ge=1, le=32, description="Número de workers")
    worker_timeout: int = Field(default=30, ge=1, description="Timeout de workers en segundos")
    
    # Configuración de cache
    cache_enabled: bool = Field(default=True, description="Activar cache")
    cache_ttl: int = Field(default=300, ge=0, description="TTL del cache en segundos")
    
    # Configuración dinámica desde JSON
    feature_flags: Dict[str, bool] = Field(default_factory=dict, description="Feature flags")
    rate_limits: Dict[str, int] = Field(default_factory=dict, description="Rate limits por endpoint")
    
    @root_validator
    def validate_environment_config(cls, values):
        """Validaciones que dependen de múltiples campos"""
        env = values.get('environment')
        worker_count = values.get('worker_count')
        
        if env == 'production' and worker_count < 2:
            raise ValueError('En producción se requieren al menos 2 workers')
        
        if env == 'development' and values.get('cache_enabled'):
            print("⚠️  Cache activado en desarrollo - considere desactivarlo")
        
        return values
    
    @validator('environment')
    def validate_environment(cls, v):
        allowed = ['development', 'staging', 'production']
        if v not in allowed:
            raise ValueError(f'Environment debe ser uno de: {allowed}')
        return v
    
    # class Config:
    #     env_prefix = "APP_"
    #     env_nested_delimiter = "__"
    #     case_sensitive = False
        
    #     @classmethod
    #     def customise_sources(
    #         cls,
    #         init_settings: SettingsSourceCallable,
    #         env_settings: SettingsSourceCallable,
    #         file_secret_settings: SettingsSourceCallable,
    #     ) -> tuple[SettingsSourceCallable, ...]:
    #         """Definir fuentes personalizadas de configuración"""
    #         return (
    #             init_settings,
    #             json_settings_source,
    #             env_settings,
    #             file_secret_settings,
    #         )

def json_settings_source(settings: BaseSettings) -> Dict[str, Any]:
    """Fuente personalizada para leer configuración desde JSON"""
    json_file = Path("config.json")
    encoding = settings.__config__.env_file_encoding
    
    if json_file.exists():
        try:
            with open(json_file, encoding=encoding) as f:
                data = json.load(f)
                print(f"📄 Configuración cargada desde {json_file}")
                return data
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing JSON config: {e}")
    
    return {}

class ConfigManager:
    """Gestor de configuración con recarga dinámica"""
    
    def __init__(self):
        self._settings: Optional[AdvancedAppSettings] = None
        self._config_hash: Optional[str] = None
    
    def load_config(self, force_reload: bool = False) -> AdvancedAppSettings:
        """Cargar configuración con cache y detección de cambios"""
        current_hash = self._calculate_config_hash()
        
        if not force_reload and self._settings and current_hash == self._config_hash:
            return self._settings
        
        try:
            self._settings = AdvancedAppSettings()
            self._config_hash = current_hash
            print("🔄 Configuración (re)cargada")
            return self._settings
        except Exception as e:
            print(f"❌ Error cargando configuración: {e}")
            if self._settings:
                print("📋 Usando configuración anterior")
                return self._settings
            raise
    
    def _calculate_config_hash(self) -> str:
        """Calcular hash de archivos de configuración para detectar cambios"""
        import hashlib
        
        hasher = hashlib.md5()
        
        # Hash de .env
        env_file = Path(".env")
        if env_file.exists():
            hasher.update(env_file.read_bytes())
        
        # Hash de config.json
        json_file = Path("config.json")
        if json_file.exists():
            hasher.update(json_file.read_bytes())
        
        return hasher.hexdigest()
    
    def get_feature_flag(self, flag_name: str, default: bool = False) -> bool:
        """Obtener estado de un feature flag"""
        config = self.load_config()
        return config.feature_flags.get(flag_name, default)
    
    def get_rate_limit(self, endpoint: str, default: int = 1000) -> int:
        """Obtener rate limit para un endpoint"""
        config = self.load_config()
        return config.rate_limits.get(endpoint, default)

if __name__ == "__main__":
    # Crear archivos de configuración de ejemplo
    
    # Archivo .env
    with open(".env", "w") as f:
        f.write("""APP_SERVICE_NAME=mi-servicio-avanzado
APP_VERSION=2.1.0
APP_ENVIRONMENT=development
APP_WORKER_COUNT=4
APP_WORKER_TIMEOUT=60

# Cloud provider
APP_CLOUD__PROVIDER=aws
APP_CLOUD__REGION=us-east-1
APP_CLOUD__CREDENTIALS__ACCESS_KEY=AKIAIOSFODNN7EXAMPLE
APP_CLOUD__CREDENTIALS__SECRET_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY

# Monitoring
APP_MONITORING__ENABLED=true
APP_MONITORING__PROMETHEUS_ENABLED=true
APP_MONITORING__PROMETHEUS_PORT=9090
APP_MONITORING__LOG_FORMAT=json
""")
    
    # Archivo config.json
    config_data = {
        "feature_flags": {
            "new_ui": True,
            "beta_feature": False,
            "advanced_search": True
        },
        "rate_limits": {
            "/api/users": 100,
            "/api/posts": 50,
            "/api/search": 20
        },
        "cache_ttl": 600
    }
    
    with open("config.json", "w") as f:
        json.dump(config_data, f, indent=2)
    
    print("📝 Archivos de configuración creados")
    
    # Usar el gestor de configuración
    config_manager = ConfigManager()
    
    try:
        settings = config_manager.load_config()
        
        print("\nConfiguración cargada:")
        print(f"Servicio: {settings.service_name} v{settings.version}")
        print(f"Entorno: {settings.environment}")
        print(f"Workers: {settings.worker_count}")
        print(f"Cloud: {settings.cloud.provider} ({settings.cloud.region})")
        print(f"Monitoreo: {'ok' if settings.monitoring.enabled else 'x'}")
        print(f"Prometheus: {'ok' if settings.monitoring.prometheus_enabled else 'x'}")
        
        # Probar feature flags
        print(f"\nFeature Flags:")
        print(f"  new_ui: {config_manager.get_feature_flag('new_ui')}")
        print(f"  beta_feature: {config_manager.get_feature_flag('beta_feature')}")
        
        # Probar rate limits
        print(f"\nRate Limits:")
        print(f"  /api/users: {config_manager.get_rate_limit('/api/users')}")
        print(f"  /api/posts: {config_manager.get_rate_limit('/api/posts')}")
        
    except Exception as e:
        print(f"❌ Error: {e}")