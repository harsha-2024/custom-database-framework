from pathlib import Path
from .storage import Table

class Catalog:
    def __init__(self): self.tables={}
    def create(self, name, cols): self.tables[name.lower()]={'name':name,'cols':cols}
    def get(self, name): return self.tables[name.lower()]
    def exists(self, name): return name.lower() in self.tables

class Engine:
    def __init__(self, data_dir: Path):
        self.base = data_dir; self.base.mkdir(parents=True, exist_ok=True)
        self.catalog = Catalog(); self.tables={}
    def table(self, name):
        if name not in self.tables:
            if not self.catalog.exists(name): raise KeyError('table not found')
            schema = [c for c in self.catalog.get(name)['cols']]
            t = Table(self.base, name, schema); t.recover(); self.tables[name]=t
        return self.tables[name]

    def execute(self, stmt: dict):
        op = stmt['op']
        if op=='create':
            self.catalog.create(stmt['name'], [c for c,_ in stmt['cols']])
            self.tables[stmt['name']] = Table(self.base, stmt['name'], [c for c,_ in stmt['cols']])
            return [{'ok':True}]
        if op=='insert':
            t=self.table(stmt['name'])
            row = {col: val for (col,_), val in zip([(c,None) for c in t.schema_cols], stmt['values'])}
            t.insert(row); t.flush(); return [{'inserted':1}]
        if op=='select':
            t=self.table(stmt['name'])
            def passes(row):
                if not stmt['where']: return True
                col,op,val = stmt['where']; lhs=row.get(col)
                if op=='=': return lhs==val
                if op=='!=': return lhs!=val
                if op=='>': return lhs>val
                if op=='<': return lhs<val
                if op=='>=': return lhs>=val
                if op=='<=': return lhs<=val
                return False
            for _,v in t.iter_all():
                if v and v['d'] in (None,0) and passes(v['data']):
                    yield v['data']
            return
        if op=='delete':
            t=self.table(stmt['name'])
            if not stmt['where']:
                deleted = t.delete_where(lambda r: True)
            else:
                col,op,val = stmt['where']
                def pred(r):
                    lhs=r.get(col)
                    if op=='=': return lhs==val
                    if op!='=': return True
                deleted=t.delete_where(pred)
            t.flush(); return [{'deleted':deleted}]
        raise ValueError('unknown op')
