import unittest
from src.persistence.connection import connect,initialize
from src.persistence.repository import Repository
from src.services.travel_service import TravelService
from src.services.flight_offers import FlightOffers
class SyncTest(unittest.TestCase):
    def test_sync(self):
        db=connect('sqlite',':memory:');initialize(db,'sqlite');s=TravelService(Repository(db,'sqlite'));f=FlightOffers(s)
        s.create_account('Admin','a@a.cl','password123','admin');s.create_account('Client','c@a.cl','password123');s.login('c@a.cl','password123')
        rows=[('Demo','AA1','2020-01-01T10:00:00+00:00','2020-01-01T12:00:00+00:00','landed')]
        f.sync_observations('SCL','EZE',rows);f.sync_observations('SCL','EZE',rows);self.assertEqual(len(f.offers()),1);f.reserve(f.offers()[0][0],[('Test','ABC')]);self.assertEqual(len(f.history()),1);db.close()
