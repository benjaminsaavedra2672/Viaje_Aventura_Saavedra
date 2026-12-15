import unittest
import tempfile
from pathlib import Path
from datetime import date,timedelta
from src.persistence.connection import connect,initialize
from src.persistence.repository import Repository
from src.services.travel_service import TravelService

class IntegratedTest(unittest.TestCase):
    def test_flow(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'test.db'; db=connect('sqlite',path); initialize(db,'sqlite'); s=TravelService(Repository(db,'sqlite'))
            s.create_account('Admin','admin@test.cl','Password123','admin'); s.login('admin@test.cl','Password123')
            a=s.save_destination('Santiago','Chile',100); b=s.save_destination('Mendoza','Argentina',200)
            p=s.create_package('Andes',[a,b]); start=str(date.today()+timedelta(days=1)); end=str(date.today()+timedelta(days=2)); d=s.publish(p,start,end,3)
            s.retire(a); self.assertEqual(len(s.itinerary(d)),2)
            s.create_account('Ana','ana@test.cl','Password123'); s.create_account('Pedro','pedro@test.cl','Password123'); s.login('ana@test.cl','Password123')
            with self.assertRaises(ValueError): s.retire(b)
            r=s.reserve(d,[('Ana','A1'),('Luis','A2')]); self.assertEqual(s.offers()[0][-1],1)
            s.login('pedro@test.cl','Password123'); self.assertEqual(s.history(r),[])
            with self.assertRaises(ValueError): s.reserve(d,[('Pedro','P1'),('Otro','P2')])
            s.reserve(d,[('Pedro','P1')]); self.assertEqual(s.offers()[0][-1],0)
            s.login('admin@test.cl','Password123'); stages=s.history(r)
            with self.assertRaises(ValueError): s.advance(stages[1][0])
            s.advance(stages[0][0]); s.advance(stages[0][0]); db.close()
            db=connect('sqlite',path); s=TravelService(Repository(db,'sqlite')); s.login('ana@test.cl','Password123'); self.assertEqual(s.history(r)[0][4],'completed'); self.assertEqual(s.reservations()[0][-2],600); db.close()
