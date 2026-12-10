class DestinationDAO:
    def __init__(self, db, engine): self.db,self.engine=db,engine
    def run(self, sql, args=(), read=False):
        cursor=self.db.cursor()
        try:
            cursor.execute(sql.replace('?', '%s') if self.engine!='sqlite' else sql,args)
            if read:
                rows=cursor.fetchall(); self.db.commit(); return rows
            result=cursor.lastrowid if sql.startswith('INSERT') else cursor.rowcount
            self.db.commit(); return result
        except Exception:
            self.db.rollback(); raise
        finally: cursor.close()
    def create(self,d): return self.run('INSERT INTO destinations(name,location,cost) VALUES (?,?,?)',(d.name,d.location,str(d.cost)))
    def list(self): return self.run('SELECT id,name,location,cost,active FROM destinations ORDER BY id',read=True)
    def get(self,id):
        rows=self.run('SELECT id,name,location,cost,active FROM destinations WHERE id=?',(id,),True)
        return rows[0] if rows else None
    def update(self,id,d): return self.run('UPDATE destinations SET name=?,location=?,cost=? WHERE id=?',(d.name,d.location,str(d.cost),id))
    def retire(self,id): return self.run('UPDATE destinations SET active=0 WHERE id=?',(id,))
