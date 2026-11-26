from src.domain.destination import Destination
class DestinationService:
    def __init__(self,dao): self.dao=dao
    def create(self,name,location,cost): return self.dao.create(Destination(name,location,cost))
    def list(self): return self.dao.list()
    def get(self,id):
        if id<=0: raise ValueError('ID inválido')
        row=self.dao.get(id)
        if row is None: raise ValueError('Destino no encontrado')
        return row
    def update(self,id,name,location,cost):
        self.get(id); self.dao.update(id,Destination(name,location,cost))
    def retire(self,id): self.get(id); self.dao.retire(id)
