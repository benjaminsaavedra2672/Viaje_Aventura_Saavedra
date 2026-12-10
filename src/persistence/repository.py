from contextlib import contextmanager

class Repository:
    def __init__(self, db, engine):
        self.db, self.engine = db, engine

    @contextmanager
    def transaction(self):
        cursor = self.db.cursor()
        try:
            if self.engine == 'sqlite':
                cursor.execute('BEGIN IMMEDIATE')
            else:
                self.db.start_transaction()
            yield cursor
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        finally:
            cursor.close()

    def execute(self, cursor, sql, args=()):
        cursor.execute(sql if self.engine == 'sqlite' else sql.replace('?', '%s'), args)
        return cursor

    def query(self, sql, args=()):
        with self.transaction() as cursor:
            return self.execute(cursor, sql, args).fetchall()
