import unittest
from unittest.mock import patch
from src.persistence.connection import connect, initialize
from src.persistence.repository import Repository
from src.services.travel_service import TravelService
from src.services.demo_service import seed_demo
from src.services.flight_service import search_flights

class Additions(unittest.TestCase):
    def test_demo(self):
        db=connect('sqlite',':memory:'); initialize(db,'sqlite')
        try:
            s=TravelService(Repository(db,'sqlite')); s.create_account('Admin','admin@example.org','password123','admin'); s.login('admin@example.org','password123'); seed_demo(s)
            self.assertEqual(len(s.offers()),3)
            seed_demo(s)
            self.assertEqual(len(s.offers()),3)
        finally: db.close()
    def test_offline(self):
        with patch.dict('os.environ',{'AVIATIONSTACK_KEY':''}):
            label,rows=search_flights('SCL','EZE'); self.assertIn('DEMOSTRACIÓN',label); self.assertEqual(len(rows),1)
            with self.assertRaises(ValueError): search_flights('S','EZE')
