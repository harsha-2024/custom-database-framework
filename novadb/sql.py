import re, sys
from pathlib import Path
from .engine import Engine

TOK = r"[A-Za-z_][A-Za-z0-9_]*|\*|>=|<=|!=|=|\(|\)|,|\d+|'[^']*'"

def tokenize(sql): return re.findall(TOK, sql)

class ParseError(Exception): pass

def parse(sql):
    t=[x for x in tokenize(sql) if x.strip()]; kw=t[0].upper()
    if kw=='CREATE':
        assert t[1].upper()=='TABLE'; name=t[2]; assert t[3]=='('
        cols=[]; i=4
        while i<len(t):
            if t[i]==')': break
            cols.append((t[i], t[i+1].upper())); i+=2
            if t[i]==',': i+=1
        return {'op':'create','name':name,'cols':cols}
    if kw=='INSERT':
        assert t[1].upper()=='INTO'; name=t[2]; assert t[3].upper()=='VALUES'; assert t[4]=='(' and t[-1]==')'
        vals=[]
        for tok in t[5:-1]:
            if tok==',': continue
            if tok.startswith("'"): vals.append(tok.strip("'"))
            elif tok.isdigit(): vals.append(int(tok))
            else: vals.append(tok)
        return {'op':'insert','name':name,'values':vals}
    if kw=='SELECT':
        i=1; proj=[]; name=None; where=None
        if t[i]=='*': proj=['*']; i+=1
        while t[i].upper()!='FROM':
            if t[i]!=',': proj.append(t[i]); i+=1
        assert t[i].upper()=='FROM'; i+=1; name=t[i]; i+=1
        if i<len(t) and t[i].upper()=='WHERE':
            col=t[i+1]; op=t[i+2]; val=t[i+3]
            if val.startswith("'"): val=val.strip("'")
            elif val.isdigit(): val=int(val)
            where=(col,op,val)
        return {'op':'select','name':name,'proj':proj,'where':where}
    if kw=='DELETE':
        assert t[1].upper()=='FROM'; name=t[2]; where=None
        if len(t)>3 and t[3].upper()=='WHERE':
            col=t[4]; op=t[5]; val=t[6]
            if val.startswith("'"): val=val.strip("'")
            elif val.isdigit(): val=int(val)
            where=(col,op,val)
        return {'op':'delete','name':name,'where':where}
    raise ParseError('unknown')

def main():
    sql=sys.stdin.read().strip()
    eng=Engine(Path('./data'))
    for stmt in [s.strip() for s in sql.split(';') if s.strip()]:
        res = eng.execute(parse(stmt))
        if res is not None:
            for r in res: print(r)

if __name__=='__main__': main()
