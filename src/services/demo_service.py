from datetime import date, timedelta


def seed_demo(service):
    service.require('admin')
    ids=[]
    for name,location,cost in [('Santiago','Chile',120000),('Mendoza','Argentina',150000),('Buenos Aires','Argentina',210000),('Río de Janeiro','Brasil',290000)]:
        existing=next((r for r in service.destinations() if r[1]==name and r[2]==location),None)
        ids.append(existing[0] if existing else service.save_destination(name,location,cost))
    for name,stops,days in [('Escapada a Mendoza',ids[:2],30),('Aventura Argentina',ids[1:3],45),('Ruta de Sudamérica',ids[2:],60)]:
        existing=next((r for r in service.packages() if r[1]==name),None)
        package=existing[0] if existing else service.create_package(name,stops)
        if service.repo.query('SELECT id FROM package_departures WHERE package_id=? AND start_date>=?',(package,str(date.today()))): continue
        start=date.today()+timedelta(days=days)
        service.publish(package,str(start),str(start+timedelta(days=4)),12)


def initialize_demo(service):
    # Bootstrap only once, independently of the first account's role.
    from src.domain.account import Account
    if service.repo.query("SELECT name FROM app_settings WHERE name='demo_initialized'"):
        return
    previous=service.account
    try:
        service.account=Account(0,'Bootstrap','admin')
        if not service.offers():
            seed_demo(service)
        with service.repo.transaction() as c:
            service.repo.execute(c,"INSERT INTO app_settings(name) VALUES ('demo_initialized')")
    finally:
        service.account=previous
