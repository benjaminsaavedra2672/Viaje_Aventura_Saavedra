import os, sqlite3
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]

def connect(engine='sqlite', path=None):
    if engine == 'sqlite':
        path = path or os.getenv('DATABASE_PATH', 'data/viajes_aventura.db')
        if path != ':memory:':
            path = ROOT / path
            path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.execute('PRAGMA foreign_keys=ON')
        return db
    if engine not in ('mysql','mariadb'):
        raise ValueError('Motor no válido')
    import mysql.connector
    return mysql.connector.connect(host=os.getenv('MYSQL_HOST','localhost'), port=int(os.getenv('MYSQL_PORT','3306')), user=os.getenv('MYSQL_USER','root'), password=os.getenv('MYSQL_PASSWORD',''), database=os.getenv('MYSQL_DATABASE','viajes_aventura'))

def initialize(db, engine):
    cursor = db.cursor()
    try:
        for statement in (ROOT / 'sql' / f'{"sqlite" if engine == "sqlite" else "mysql"}.sql').read_text().split(';'):
            if statement.strip(): cursor.execute(statement)
        cursor.execute('CREATE TABLE IF NOT EXISTS app_settings (name VARCHAR(100) PRIMARY KEY)')
        cursor.execute('CREATE TABLE IF NOT EXISTS flight_cancellations (booking_id INTEGER PRIMARY KEY, cancelled_at VARCHAR(32) NOT NULL, FOREIGN KEY(booking_id) REFERENCES flight_bookings(id))')
        db.commit()
    finally: cursor.close()
