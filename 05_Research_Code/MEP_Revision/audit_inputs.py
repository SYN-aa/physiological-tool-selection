from pathlib import Path
import sys,json,csv,gc
import numpy as np
from local_paths import ROOT, SOURCE, DATA, OUT
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0,str(SOURCE/'02_Code/physiological_tool_selection'))
from pmtools.protocol import FrozenDesign
from pmtools.adapters import DatasetAdapters
d=FrozenDesign();a=DatasetAdapters(DATA,design=d)
rows=[]
for i,p in enumerate(d.people.values()):
    if p['source']=='VITALDB':continue # all its qualified windows were checked separately
    gen=None
    row=dict(source=p['source'],subject=p['subject'],role=p['role'],scope='first qualified window per frozen person; not all native samples',status='',error='')
    try:
        gen=a.iter_person(p['subject']);w=next(gen);w.validate()
        assert abs(w.end-w.start-10)<1e-5
        for s in w.signals.values():assert len(s.values)>0 and s.fs>0
        row.update(status='passed',record=w.record,modalities=','.join(w.signals),duration=w.end-w.start)
        del w
    except Exception as exc:row.update(status='failed',error=repr(exc))
    finally:
        if gen is not None:gen.close()
        gc.collect()
    rows.append(row)
    if len(rows)%20==0:print('AUDIT_PEOPLE',len(rows),flush=True)
with (OUT/'non_AF_first_window_audit.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=['source','subject','role','scope','status','error','record','modalities','duration']);writer.writeheader();writer.writerows(rows)
print('AUDIT_DONE',len(rows),'failures',sum(r['status']!='passed' for r in rows),flush=True)
