#!/usr/bin/env python3
"""
Dataclass - Ejemplos básicos del decorador @dataclass
"""
from dataclasses import dataclass, field, asdict, astuple
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

@dataclass
class Person:
    """Clase básica de persona con @dataclass"""
    name: str
    age: int
    email: str
    active: bool = True

@dataclass
class Address:
    """Dirección con campos opcionales"""
    street: str
    city: str
    country: str = "España"
    postal_code: Optional[str] = None

@dataclass
class Product:
    """Producto con validaciones en __post_init__"""
    name: str
    price: float
    category: str
    stock: int = 0
    tags: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        """Validaciones después de la inicialización"""
        if self.price < 0:
            raise ValueError("El precio no puede ser negativo")
        if self.stock < 0:
            raise ValueError("El stock no puede ser negativo")
        if not self.name.strip():
            raise ValueError("El nombre no puede estar vacío")

@dataclass(frozen=True)
class Config:
    """Configuración inmutable (frozen=True)"""
    app_name: str
    version: str
    debug: bool = False
    max_connections: int = 100

@dataclass(order=True)
class Score:
    """Puntuación ordenable (order=True)"""
    player_name: str = field(compare=False)  # No usar en comparaciones
    points: int
    level: int
    timestamp: datetime = field(default_factory=datetime.now, compare=False)

@dataclass
class ShoppingCart:
    """Carrito de compras con métodos personalizados"""
    customer: Person
    items: List[Product] = field(default_factory=list)
    shipping_address: Optional[Address] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_item(self, product: Product, quantity: int = 1) -> None:
        """Agregar producto al carrito"""
        for _ in range(quantity):
            self.items.append(product)
    
    def remove_item(self, product_name: str) -> bool:
        """Remover producto del carrito por nombre"""
        for i, item in enumerate(self.items):
            if item.name == product_name:
                del self.items[i]
                return True
        return False
    
    @property
    def total(self) -> float:
        """Calcular total del carrito"""
        return sum(item.price for item in self.items)
    
    @property
    def item_count(self) -> int:
        """Contar items en el carrito"""
        return len(self.items)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convertir a diccionario serializable"""
        return {
            "customer": asdict(self.customer),
            "items": [asdict(item) for item in self.items],
            "shipping_address": asdict(self.shipping_address) if self.shipping_address else None,
            "metadata": self.metadata,
            "total": self.total,
            "item_count": self.item_count
        }

def demonstrate_basic_usage():
    """Demostrar uso básico de dataclass"""
    print("=== USO BÁSICO DE DATACLASS ===")
    
    # Crear instancias
    person = Person("Ana García", 28, "ana@email.com")
    print(f"Persona: {person}")
    print(f"Activa: {person.active}")
    
    # Convertir a diccionario y tupla
    person_dict = asdict(person)
    person_tuple = astuple(person)
    print(f"Como dict: {person_dict}")
    print(f"Como tuple: {person_tuple}")

def demonstrate_validation():
    """Demostrar validaciones en __post_init__"""
    print("\n=== VALIDACIONES CON __POST_INIT__ ===")
    
    # Producto válido
    try:
        product = Product("Laptop", 1200.0, "Electronics", 5, ["ordenador", "portátil"])
        print(f"Producto válido: {product}")
    except ValueError as e:
        print(f"Error: {e}")
    
    # Producto inválido - precio negativo
    try:
        invalid_product = Product("Producto malo", -100.0, "Test")
        print(f"Esto no debería imprimirse: {invalid_product}")
    except ValueError as e:
        print(f"Error capturado: {e}")

def demonstrate_frozen_dataclass():
    """Demostrar dataclass inmutable (frozen)"""
    print("\n=== DATACLASS INMUTABLE (FROZEN) ===")
    
    config = Config("Mi App", "1.0.0", True, 200)
    print(f"Config: {config}")
    
    # Intentar modificar (fallará)
    try:
        config.debug = False  # Esto lanzará excepción
    except Exception as e:
        print(f"No se puede modificar objeto frozen: {type(e).__name__}")

def demonstrate_ordering():
    """Demostrar ordenamiento automático"""
    print("\n=== ORDENAMIENTO AUTOMÁTICO ===")
    
    scores = [
        Score("Alice", 100, 5),
        Score("Bob", 150, 3),
        Score("Charlie", 100, 7),
        Score("Diana", 200, 8)
    ]
    
    print("Puntuaciones originales:")
    for score in scores:
        print(f"  {score}")
    
    # Ordenar automáticamente por (points, level)
    sorted_scores = sorted(scores)
    print("\nPuntuaciones ordenadas:")
    for score in sorted_scores:
        print(f"  {score}")

def demonstrate_shopping_cart():
    """Demostrar uso complejo con carrito de compras"""
    print("\n=== CARRITO DE COMPRAS COMPLEJO ===")
    
    # Crear customer y productos
    customer = Person("Luis Martín", 35, "luis@email.com")
    address = Address("Calle Mayor 123", "Madrid", "España", "28001")
    
    laptop = Product("MacBook Pro", 2500.0, "Electronics", 3, ["apple", "laptop"])
    mouse = Product("Mouse USB", 25.0, "Accessories", 50, ["usb", "mouse"])
    
    # Crear carrito
    cart = ShoppingCart(
        customer=customer,
        shipping_address=address,
        metadata={"discount_code": "SAVE10", "source": "web"}
    )
    
    # Agregar items
    cart.add_item(laptop, 1)
    cart.add_item(mouse, 2)
    
    print(f"Cliente: {cart.customer.name}")
    print(f"Items: {cart.item_count}")
    print(f"Total: €{cart.total:.2f}")
    
    # Convertir a JSON
    cart_json = json.dumps(cart.to_dict(), indent=2, default=str)
    print(f"\nCarrito como JSON:\n{cart_json}")

if __name__ == "__main__":
    demonstrate_basic_usage()
    demonstrate_validation()
    demonstrate_frozen_dataclass()
    demonstrate_ordering()
    demonstrate_shopping_cart()