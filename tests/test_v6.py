import unittest
from datetime import datetime,timedelta
from src.persistence.connection import connect,initialize
from src.persistence.repository import Repository
from src.services.travel_service import TravelService
from src.services.demo_service import initialize_demo
from src.services.flight_offers import FlightOffers
class V6(unittest.TestCase):
    def test_bootstrap_and_cancellations(self):
        db=connect('sqlite',':memory:'); initialize(db,'sqlite'); s=TravelService(Repository(db,'sqlite'))
        initialize_demo(s); initialize_demo(s); self.assertIsNone(s.account)
        s.create_account('Admin','a@a.cl','password123','admin'); s.create_account('Client','c@a.cl','password123'); s.create_account('Other','o@a.cl','password123')
        s.login('a@a.cl','password123'); f=FlightOffers(s); start=datetime.now()+timedelta(days=2)
        i=f.publish('Demo','D1',' scl ','eze',start.isoformat(),(start+timedelta(hours=2)).isoformat(),100,2,'Demo')
        s.login('c@a.cl','password123'); self.assertEqual(len(s.offers()),3); self.assertEqual(f.offers()[0][3:5],('SCL','EZE'))
        d=s.offers()[0][0]; r=s.reserve(d,[('Test','P1')]); f.reserve(i,[('Test','P1')]); b=f.history()[0][0]
        s.login('o@a.cl','password123')
        with self.assertRaises(ValueError): s.cancel(r)
        with self.assertRaises(ValueError): f.cancel(b)
        s.login('c@a.cl','password123'); s.cancel(r); f.cancel(b)
        self.assertEqual(s.offers()[0][5],12); self.assertEqual(f.offers()[0][8],2); self.assertEqual(s.reservations()[0][-1],'cancelled'); self.assertEqual(f.history()[0][-1],'cancelled')
        with self.assertRaises(ValueError): f.cancel(b)
        with self.assertRaises(ValueError): s.cancel(r)
        s.reserve(d,[('Test','P1')]); db.close()
