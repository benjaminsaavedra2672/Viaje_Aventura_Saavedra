"""Run against an empty disposable MySQL database configured via environment."""
from src.persistence.connection import connect, initialize
from src.persistence.destination_dao import DestinationDAO
from src.services.destination_service import DestinationService

def main():
    db=connect('mysql'); initialize(db,'mysql')
    try:
        service=DestinationService(DestinationDAO(db,'mysql'))
        if service.list(): raise RuntimeError('Utilice una base de pruebas vacía')
        ids=[service.create(n,l,c) for n,l,c in [('Santiago','Chile',100),('Mendoza','Argentina',200),('Buenos Aires','Argentina',300)]]
        assert len(service.list())==3
        try: service.create('', 'Chile', 0)
        except ValueError: pass
        else: raise AssertionError('Validación fallida')
        service.update(ids[0],'Santiago','Chile',150); service.retire(ids[0])
    finally: db.close()
    db=connect('mysql')
    try:
        service=DestinationService(DestinationDAO(db,'mysql'))
        assert service.get(ids[0])[3:]==(150,0)
        print('CRUD MySQL y persistencia: OK')
    finally: db.close()
if __name__=='__main__': main()
