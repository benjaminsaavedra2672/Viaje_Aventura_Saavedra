def fields(): return input('Nombre: '),input('Ubicación: '),input('Costo: ')
def menu(service):
    while True:
        print('\nVIAJES AVENTURA | DESTINOS\n1. Registrar\n2. Listar\n3. Buscar\n4. Modificar\n5. Retirar\n0. Salir')
        try:
            op=input('Opción: ')
            if op=='0': return
            if op=='1': print('Registrado:',service.create(*fields()))
            elif op=='2':
                for row in service.list(): print(*row)
            elif op=='3': print(service.get(int(input('ID: '))))
            elif op=='4': service.update(int(input('ID: ')),*fields()); print('Actualizado')
            elif op=='5': service.retire(int(input('ID: '))); print('Retirado (historial conservado)')
            else: print('Opción inválida')
        except (EOFError,KeyboardInterrupt): return
        except Exception as exc: print('No se pudo completar:', type(exc).__name__, str(exc) if isinstance(exc,ValueError) else 'Revise datos o conexión; posible duplicado.')
