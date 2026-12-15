"""Coarse title consistency screen. Does not interpret the scope of any grant."""
from common import *
rows=[]
for r in load(E/'provenance.csv'):
    i=r['id'];doc=' '.join((folder(i)/r['license_file']).read_text(errors='replace').lower().split())
    text=(folder(i)/'board.kicad_pcb').read_text(errors='replace')
    tags=sorted(set(re.findall(r'(?i)(?:CERN[- ]OHL[- ]?[WPS]?(?:[- ]?v?2(?:\.0)?)?|CC[- ]BY(?:[- ]SA)?(?:[- ]4\.0)?|\bGPL[- ]?v?[23](?:\.0)?|\bMIT License\b|Apache[- ]2\.0)',text)))
    k=r['licence']
    tokens={'MIT':'mit license','CC0-1.0':'cc0 1.0','Apache-2.0':'apache license','GPL-3.0':'gnu general public license','BSD-3-Clause':'bsd 3-clause','CC-BY-4.0':'attribution 4.0','CC-BY-SA-4.0':'attribution-sharealike 4.0'}
    token=tokens.get(k,'cern open hardware licence')
    rows.append(dict(id=i,licence=k,file=r['license_file'],expected_phrase=token,contains_phrase=int(token in doc),embedded_tags='|'.join(tags)))
table(E/'licensing.csv',rows)
print('flagged',[r for r in rows if not r['contains_phrase']]);print('tags',[(r['id'],r['licence'],r['embedded_tags']) for r in rows if r['embedded_tags']][:45])
