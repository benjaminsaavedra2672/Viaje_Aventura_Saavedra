from datetime import datetime,timedelta
from tkinter import messagebox
from src.services.flight_offers import FlightOffers

class FlightPages:
    def publish_flight(self, row=None, origin='SCL', destination='EZE'):
        tomorrow=datetime.now()+timedelta(days=1)
        airline,code=(row[:2] if row else ('Aerolínea de ejemplo','DE100'))
        data=self.form('Publicar vuelo',[('Aerolínea',airline or ''),('Código',code or ''),('Origen IATA',origin),('Destino IATA',destination),('Salida local AAAA-MM-DD HH:MM',tomorrow.strftime('%Y-%m-%d %H:%M')),('Llegada local AAAA-MM-DD HH:MM',(tomorrow+timedelta(hours=2)).strftime('%Y-%m-%d %H:%M')),('Precio CLP','129990'),('Cupos','12')])
        if data:
            FlightOffers(self.service).publish(*data[:7],int(data[7]),'Referencia externa' if row else 'Demostración'); self.flights()

    def flight_offers(self):
        service=FlightOffers(self.service); admin=self.service.account.role=='admin'
        rows=service.offers()
        if not admin: rows=[r for r in rows if r[10] and r[8]>0 and datetime.fromisoformat(r[5])>datetime.now()]
        def reserve():
            row=self.selected(); data=self.form('Reserva de vuelo',[('Cantidad de pasajeros','1')])
            if not data:return
            count=int(data[0])
            if not 1<=count<=row[8]:raise ValueError('Cantidad inválida.')
            people=[]
            for i in range(count):
                person=self.form(f'Pasajero {i+1}',[('Nombre',''),('Documento','')])
                if not person:return
                people.append(person)
            if messagebox.askyesno('Confirmar reserva',f'Total: $ {row[7]*count:,.0f} CLP. No se cobra dinero ni se emite un pasaje real.'):
                service.reserve(row[0],people); messagebox.showinfo('Reserva','Reserva registrada.'); self.flight_history()
        def edit():
            row=self.selected(); data=self.form('Editar oferta',[('Precio',row[7]),('Capacidad total',row[8]),('Activa: 1 sí / 0 no',row[10])])
            if data:
                if data[2] not in ('0','1'):raise ValueError('Estado inválido.')
                service.edit(row[0],data[0],int(data[1]),data[2]=='1'); self.flights()
        actions=[('Nuevo vuelo',self.publish_flight),('Editar / retirar',edit)] if admin else [('Reservar vuelo',reserve)]
        self.table('Vuelos reservables',('ID','Aerolínea','Vuelo','Origen','Destino','Salida local','Llegada local','CLP','Cupos libres','Fuente','Activo'),rows,actions)

    def flight_history(self):
        service=FlightOffers(self.service)
        def cancel():
            if messagebox.askyesno('Cancelar','¿Cancelar el pasaje académico seleccionado?'):
                service.cancel(self.selected()[0]); self.flight_history()
        rows=[(*r[:-1], 'Cancelada' if r[-1]=='cancelled' else 'Confirmada') for r in service.history()]
        self.table('Historial de vuelos',('ID','Vuelo','Origen','Destino','Salida','Pasajero','CLP','Estado'),rows,[('Cancelar pasaje',cancel)])
