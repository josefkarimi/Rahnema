"""db package: expose models and seed for easy imports."""
from .models import Base, Product, Supplier, Purchase, Sale  # noqa: F401
from .seed import seed  # noqa: F401

__all__ = ["Base", "Product", "Supplier", "Purchase", "Sale", "seed"]
