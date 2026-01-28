from pathlib import Path
import json, os, time, random

class WAL:
    def __init__(self, dirpath: Path):
        self.dir = dirpath; self.dir.mkdir(parents=True, exist_ok=True)
        self.path = self.dir / 'wal.log'
        self.f = open(self.path, 'a+', encoding='utf-8')
    def append(self, rec: dict):
        self.f.write(json.dumps(rec, separators=(',',':')) + '
'); self.f.flush()
    def replay(self):
        self.f.seek(0)
        for ln in self.f:
            ln = ln.strip()
            if ln: yield json.loads(ln)

class MemTable:
    def __init__(self): self.kv = {}
    def put(self, k, v): self.kv[k] = v
    def delete(self, k): self.kv[k] = None
    def flush(self):
        items = sorted(self.kv.items(), key=lambda x: x[0])
        self.kv.clear(); return items

class SSTable:
    def __init__(self, dirpath: Path, file_id: str):
        self.path = dirpath / f"{file_id}.jsonl"
    def write(self, items):
        with open(self.path, 'w', encoding='utf-8') as f:
            for k,v in items:
                f.write(json.dumps({'k':k,'v':v}, separators=(',',':'))+'
')
    def scan(self):
        if not self.path.exists(): return
        with open(self.path, 'r', encoding='utf-8') as f:
            for ln in f:
                row = json.loads(ln); yield row['k'], row['v']

def new_sstable_id():
    return f"sst-{int(time.time()*1000)}-{os.getpid()}-{random.randint(1000,9999)}"

class Table:
    def __init__(self, base: Path, name: str, schema_cols: list[str]):
        self.base = base / name; self.base.mkdir(parents=True, exist_ok=True)
        self.schema_cols = schema_cols
        self.mem = MemTable(); self.sst_files = []
        self.wal = WAL(self.base)
    def recover(self):
        for rec in self.wal.replay():
            if rec['op']=='put': self.mem.put(rec['k'], rec['v'])
            elif rec['op']=='del': self.mem.delete(rec['k'])
    def key_for_row(self, row: dict):
        return str(row[self.schema_cols[0]])
    def insert(self, row: dict):
        k = self.key_for_row(row)
        self.wal.append({'op':'put','k':k,'v':{'data':row,'c':0,'d':None}})
        self.mem.put(k, {'data':row,'c':0,'d':None})
    def delete_where(self, pred):
        deleted=0
        for k,v in self.iter_all():
            if v and pred(v['data']):
                self.wal.append({'op':'put','k':k,'v':{'data':v['data'],'c':0,'d':1}})
                self.mem.put(k, {'data':v['data'],'c':0,'d':1}); deleted+=1
        return deleted
    def flush(self):
        items = self.mem.flush()
        if items:
            fid = new_sstable_id(); sst=SSTable(self.base, fid)
            sst.write(items); self.sst_files.append(fid)
    def iter_all(self):
        merged={}
        for fid in self.sst_files:
            for k,v in SSTable(self.base,fid).scan(): merged[k]=v
        for k,v in self.mem.kv.items(): merged[k]=v
        for k in sorted(merged.keys()): yield k, merged[k]
