"""Optional live flight observations; never treated as bookable fares."""
import json
from urllib.request import urlopen, Request
from urllib.parse import urlencode
import os


def search_flights(origin, destination):
    origin, destination = origin.strip().upper(), destination.strip().upper()
    if any(len(x)!=3 or not x.isascii() or not x.isalpha() for x in (origin,destination)):
        raise ValueError('Ingresa códigos IATA de tres letras, por ejemplo SCL y EZE.')
    key = os.getenv('AVIATIONSTACK_KEY','').strip()
    if key:
        try:
            query = urlencode(dict(access_key=key, dep_iata=origin, arr_iata=destination, limit=30))
            with urlopen(Request('https://api.aviationstack.com/v1/flights?'+query),timeout=12) as response:
                data=json.load(response)
            if 'error' in data: raise ValueError('API no disponible')
            return 'Datos consultados a Aviationstack; sin tarifas ni cupos confirmados.', [((r.get('airline') or {}).get('name'),(r.get('flight') or {}).get('iata'),(r.get('departure') or {}).get('scheduled'),(r.get('arrival') or {}).get('scheduled'),r.get('flight_status')) for r in data['data']]
        except (OSError,ValueError,KeyError,TypeError):
            reason='API no disponible. '
    else: reason='API sin configurar. '
    return reason+'DEMOSTRACIÓN: datos de ejemplo; consulta las ofertas locales disponibles.', [('Aerolínea de ejemplo','DE100',origin+' 09:00',destination+' 11:30','Ejemplo')]
