#!/usr/bin/env python3
"""Demonstração local: fila SQLite; nenhum envio externo."""
import argparse
import json
import sqlite3
import sys
import time
from pathlib import Path

SCHEMA = '''
CREATE TABLE IF NOT EXISTS records(id TEXT PRIMARY KEY, item TEXT NOT NULL, category TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS notices(id TEXT PRIMARY KEY, message TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS queue(id TEXT PRIMARY KEY, attempts INTEGER NOT NULL DEFAULT 0, last_error TEXT NOT NULL, fail_until INTEGER NOT NULL DEFAULT 0, due REAL NOT NULL DEFAULT 0, exhausted INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS attempts(id TEXT NOT NULL, attempt INTEGER NOT NULL, result TEXT NOT NULL, PRIMARY KEY(id, attempt));
'''
MAX_ATTEMPTS = 3

def transaction(db, fn, retries=8, delay=.1):
    # Um lock que impeça a escrita não pode ser registrado nesse mesmo banco.
    for n in range(retries):
        try:
            with sqlite3.connect(str(db), timeout=.05, isolation_level=None) as con:
                con.execute('BEGIN IMMEDIATE')
                for stmt in SCHEMA.split(';'):
                    if stmt.strip(): con.execute(stmt)
                out=fn(con)
                con.commit()
                return out
        except sqlite3.OperationalError as e:
            if not any(x in str(e).lower() for x in ('locked','busy')) or n+1 == retries: raise
            print(json.dumps({'sqlite_retry':n+1,'delay':delay * 2**n}),file=sys.stderr,flush=True)
            time.sleep(delay * 2**n)

def _attempt(con, event_id, item, fail_until, base_delay):
    category = 'leitura' if item.lower() in ('livro', 'revista') else 'outros'
    row=con.execute('SELECT item FROM records WHERE id=?',(event_id,)).fetchone()
    if row and row[0] != item: raise ValueError('chave de idempotência reutilizada com conteúdo diferente')
    if not row: con.execute('INSERT INTO records VALUES(?,?,?)',(event_id,item,category))
    if con.execute('SELECT 1 FROM notices WHERE id=?',(event_id,)).fetchone():
        return {'id':event_id,'status':'duplicate','category':category}
    queued=con.execute('SELECT attempts,fail_until,exhausted FROM queue WHERE id=?',(event_id,)).fetchone()
    if queued and queued[2]: return {'id':event_id,'status':'exhausted','category':category}
    if queued: fail_until=queued[1]
    attempt=(queued[0] if queued else 0)+1
    if attempt <= fail_until:
        exhausted=int(attempt>=MAX_ATTEMPTS)
        status='exhausted' if exhausted else 'pending'
        con.execute('INSERT INTO queue VALUES(?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET attempts=excluded.attempts,last_error=excluded.last_error,fail_until=excluded.fail_until,due=excluded.due,exhausted=excluded.exhausted', (event_id,attempt,'falha simulada de aviso local',fail_until,time.time()+base_delay*2**(attempt-1),exhausted))
    else:
        con.execute('INSERT INTO notices VALUES(?,?)',(event_id,f'Aviso local simulado: {category}'))
        con.execute('DELETE FROM queue WHERE id=?',(event_id,))
        status='delivered'
    con.execute('INSERT INTO attempts VALUES(?,?,?)',(event_id,attempt,status))
    return {'id':event_id,'status':status,'category':category,'attempt':attempt}

def process(db,event_id,item,fail_until=0,base_delay=.2):
    if fail_until < 0: raise ValueError('fail_until negativo')
    return transaction(db,lambda con:_attempt(con,event_id,item,fail_until,base_delay))

def consume(db,base_delay=.2):
    def work(con):
        row=con.execute('SELECT q.id,r.item,q.fail_until FROM queue q JOIN records r ON r.id=q.id WHERE q.exhausted=0 AND q.due<=? ORDER BY q.due,q.id LIMIT 1',(time.time(),)).fetchone()
        return _attempt(con,*row,base_delay) if row else None
    return transaction(db,work)

def snapshot(db):
    return transaction(db,lambda con:{name:con.execute('SELECT count(*) FROM '+name).fetchone()[0] for name in ('records','notices','queue','attempts')})

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--db',required=True); p.add_argument('--id'); p.add_argument('--item',default='livro')
    p.add_argument('--fail-until',type=int,default=0); p.add_argument('--consume',action='store_true')
    p.add_argument('--duration',type=float,default=5); p.add_argument('--base-delay',type=float,default=.2)
    a=p.parse_args()
    if a.duration < 0 or a.base_delay < 0: p.error('valores negativos não permitidos')
    if a.consume:
        end=time.monotonic()+a.duration
        while time.monotonic()<end:
            out=consume(Path(a.db),a.base_delay)
            if out: print(json.dumps(out,ensure_ascii=False),flush=True)
            else: time.sleep(.05)
    else:
        if not a.id: p.error('--id obrigatório sem --consume')
        print(json.dumps(process(Path(a.db),a.id,a.item,a.fail_until,a.base_delay),ensure_ascii=False))
if __name__=='__main__': main()
