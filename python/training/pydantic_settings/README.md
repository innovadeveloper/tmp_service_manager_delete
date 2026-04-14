# Pydantic Settings - Training Examples

## Qué es Pydantic Settings
Extensión de Pydantic para manejar configuraciones de aplicaciones con validación automática desde múltiples fuentes.

## Ejemplos incluidos

### 1. `basic_settings.py`
- Configuración básica con `BaseSettings`
- Validaciones personalizadas con `@validator`
- Variables de entorno con prefijos
- Configuraciones anidadas
- Generación automática de archivos .env

**Ejecutar:**
```bash
python basic_settings.py
```

### 2. `advanced_settings.py`
- Múltiples fuentes de configuración (JSON + ENV)
- Validaciones cruzadas con `@root_validator`
- Feature flags dinámicos
- Gestor de configuración con recarga
- Detección de cambios en archivos

**Ejecutar:**
```bash
python advanced_settings.py
```

## Conceptos clave

### Fuentes de configuración (por prioridad)
1. Argumentos del constructor
2. Variables de entorno
3. Archivos (`.env`, JSON, etc.)
4. Valores por defecto

### Características principales
- **Validación automática**: Types hints + validators
- **Variables de entorno**: Con prefijos y delimitadores
- **Configuración anidada**: Settings dentro de settings
- **Fuentes personalizadas**: JSON, YAML, APIs, etc.
- **Recarga dinámica**: Detectar cambios en archivos

### Configuración de clase
```python
class Config:
    env_prefix = "APP_"              # Prefijo para env vars
    env_nested_delimiter = "__"      # Separador para nested
    env_file = ".env"               # Archivo de variables
    case_sensitive = False          # Ignorar mayúsculas
```

### Validaciones
- `@validator`: Validar un campo específico
- `@root_validator`: Validar múltiples campos juntos
- `Field()`: Restricciones y metadatos

### Variables de entorno anidadas
```bash
# Para cloud.provider.region
APP_CLOUD__PROVIDER__REGION=us-east-1
```

## Casos de uso comunes
- Configuración de aplicaciones web
- Settings de microservicios
- Configuración de CI/CD
- Feature flags dinámicos
- Configuración por entornos (dev/staging/prod)