# Dataclass - Training Examples

## Qué es @dataclass
Decorador de Python 3.7+ que genera automáticamente métodos especiales (`__init__`, `__repr__`, etc.) para clases que principalmente almacenan datos.

## Ejemplos incluidos

### 1. `basic_dataclass.py`
- Uso básico del decorador `@dataclass`
- Campos con valores por defecto y `field()`
- Validaciones con `__post_init__`
- Clases inmutables con `frozen=True`
- Ordenamiento automático con `order=True`
- Conversión a dict/tuple con `asdict()` y `astuple()`

**Ejecutar:**
```bash
python basic_dataclass.py
```

### 2. `advanced_dataclass.py`
- Herencia entre dataclasses
- Optimización de memoria con `slots=True`
- Variables de clase con `ClassVar`
- Campos no almacenados con `InitVar`
- Campos computados y derivados
- Función `replace()` para copias inmutables
- Sistemas complejos (cache, eventos, logs)

**Ejecutar:**
```bash
python advanced_dataclass.py
```

## Conceptos clave

### Parámetros del decorador
- `init=True`: Generar `__init__()`
- `repr=True`: Generar `__repr__()`
- `eq=True`: Generar `__eq__()`
- `order=False`: Generar métodos de comparación
- `unsafe_hash=False`: Generar `__hash__()`
- `frozen=False`: Hacer inmutable

### field() - Configuración avanzada
```python
@dataclass
class Example:
    # Default factory para objetos mutables
    items: List[str] = field(default_factory=list)
    
    # Campo no incluido en __init__
    computed: str = field(init=False)
    
    # Campo no incluido en __repr__
    secret: str = field(repr=False)
    
    # Campo no usado en comparaciones
    metadata: dict = field(compare=False)
```

### Tipos especiales
- `InitVar[T]`: Parámetro de inicialización que no se almacena
- `ClassVar[T]`: Variable de clase (no de instancia)

### Métodos especiales
- `__post_init__()`: Ejecutado después de `__init__()`
- Validaciones y campos computados

### Funciones útiles
- `fields()`: Obtener información de campos
- `asdict()`: Convertir a diccionario
- `astuple()`: Convertir a tupla
- `replace()`: Crear copia con cambios

## Casos de uso comunes
- DTOs (Data Transfer Objects)
- Configuraciones de aplicaciones
- Modelos de datos simples
- Value objects
- Respuestas de APIs
- Estados de aplicaciones

## Ventajas sobre clases normales
1. **Menos boilerplate**: Métodos automáticos
2. **Type hints**: Mejor documentación
3. **Inmutabilidad**: Opción frozen
4. **Comparaciones**: Ordenamiento automático
5. **Introspección**: Acceso a metadatos de campos