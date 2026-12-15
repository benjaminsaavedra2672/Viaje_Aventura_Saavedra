import unittest
from datetime import datetime,timedelta
from src.persistence.connection import connect,initialize
from src.persistence.repository import Repository
from src.services.travel_service import TravelService
from src.services.flight_offers import FlightOffers
class FlightTest(unittest.TestCase):
    def test_booking(self):
        db=connect('sqlite',':memory:'); initialize(db,'sqlite'); s=TravelService(Repository(db,'sqlite')); f=FlightOffers(s)
        s.create_account('Admin','a@a.cl','password123','admin'); s.create_account('Client','c@a.cl','password123'); s.create_account('Other','o@a.cl','password123'); s.login('a@a.cl','password123')
        start=datetime.now()+timedelta(days=2); i=f.publish('Demo','DE100','SCL','EZE',start.isoformat(),(start+timedelta(hours=2)).isoformat(),100,1,'Demo')
        s.login('c@a.cl','password123'); f.reserve(i,[('Uno','TEST1')]); self.assertEqual(len(f.history()),1)
        with self.assertRaises(ValueError):f.reserve(i,[('Dos','TEST2')])
        with self.assertRaises(ValueError):f.edit(i,200,2,True)
        s.login('o@a.cl','password123'); self.assertEqual(f.history(),[])
        s.login('a@a.cl','password123'); f.edit(i,200,2,True); self.assertEqual(f.history()[0][-2],100); db.close()
