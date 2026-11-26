import unittest, tempfile, sqlite3
from pathlib import Path
from src.persistence.connection import connect,initialize
from src.persistence.destination_dao import DestinationDAO
from src.services.destination_service import DestinationService
class TestCRUD(unittest.TestCase):
    def test_flow(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'test.db'; db=connect('sqlite',path); initialize(db,'sqlite'); initialize(db,'sqlite'); s=DestinationService(DestinationDAO(db,'sqlite'))
            a=s.create('Santiago','Chile',100); s.create('Mendoza','Argentina',200); s.create('Buenos Aires','Argentina',300)
            self.assertEqual(len(s.list()),3)
            with self.assertRaises(ValueError): s.create('','Chile',0)
            with self.assertRaises(sqlite3.IntegrityError): s.create('Santiago','Chile',100)
            with self.assertRaises(ValueError): s.get(999)
            s.update(a,'Santiago','Chile',150); s.retire(a); db.close()
            db=connect('sqlite',path); s=DestinationService(DestinationDAO(db,'sqlite')); self.assertEqual(s.get(a)[3:],(150,0)); db.close()
