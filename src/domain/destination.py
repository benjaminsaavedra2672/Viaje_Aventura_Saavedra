from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
@dataclass(frozen=True)
class Destination:
    name: str
    location: str
    cost: Decimal
    def __post_init__(self):
        for field in ('name','location'):
            value = getattr(self,field).strip()
            if not value or len(value)>100: raise ValueError('Nombre y ubicación obligatorios (máximo 100 caracteres)')
            object.__setattr__(self,field,value)
        try:
            cost=Decimal(str(self.cost))
            if not cost.is_finite() or cost<0 or cost>Decimal('9999999999.99') or cost!=cost.quantize(Decimal('.01')): raise ValueError('Costo inválido')
        except InvalidOperation as exc: raise ValueError('Costo inválido') from exc
        object.__setattr__(self,'cost',cost)
