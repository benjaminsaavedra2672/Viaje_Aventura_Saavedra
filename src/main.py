import argparse, os, sys
from pathlib import Path
if __package__ in (None,''): sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.persistence.connection import connect, initialize
from src.persistence.destination_dao import DestinationDAO
from src.services.destination_service import DestinationService
from src.presentation.destination_menu import menu

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--engine',choices=['sqlite','mysql'],default=os.getenv('DB_ENGINE','sqlite')); args=parser.parse_args()
    db=None
    try:
        db=connect(args.engine); initialize(db,args.engine); menu(DestinationService(DestinationDAO(db,args.engine)))
    except Exception as exc: print('Error de inicio:',type(exc).__name__); return 1
    finally:
        if db is not None: db.close()
    return 0
if __name__=='__main__': sys.exit(main())
