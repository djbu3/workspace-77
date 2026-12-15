from common import *
def bits(i,n):
    v=report(i)['violations'][n];g=read(W/'geometry'/(i+'.json'));o=g['objects']
    p=read(folder(i)/'board.kicad_pro').get('board',{}).get('design_settings',{})
    a={};fallback={}
    for item in v['items']:
        k=item['uuid'];z=o.get(k)
        if z is None and item['description'].startswith(('Pad ','PTH pad ')):
            d=item['description'];matches=[p for p in o.values() if p['kind']=='pad' and 'of '+p['ref'] in d and ('pad '+p['name']+' ') in d.lower() and math.dist(p['pos'],[item['pos'][a] for a in 'xy'])<.00001 and (not d.startswith('PTH') or p['drill'][0]>0)]
            if len(matches)==1:
                z=matches[0];fallback[k]='legacy pad resolved by unique reference, number, position and hole type'
        if z is None and item['description'].startswith('Reference field'):
            assert k in (folder(i)/'board.kicad_pcb').read_text()
            z=dict(kind='field',pos=[item['pos'][a] for a in 'xy'],layer='F.SilkS');fallback[k]='reference UUID in board, point at DRC anchor'
        if z:
            a[k]=z
            if 'parent'in z:a[z['parent']]=o[z['parent']]
    flags=p.get('rule_severities',{});exc=p.get('drc_exclusions',[])
    return dict(id=i,index=n,fallback=fallback,marker=v,objects=a,source=read(folder(i)/'SOURCE.json')['url'],rules=p.get('rules'),setting=flags.get(v['type'],'implicit / legacy key'),related_exclusions=[s for s in exc if any(t['uuid'] in str(s) for t in v['items'])],outline_valid=g['valid'])
if __name__=='__main__':
    (E/'cases').mkdir(exist_ok=True)
    for r in load(E/'selection.csv'):
        i=r['id'];n=int(r['index']);m=int(r['no'])
        if not (W/'geometry'/(i+'.json')).exists():print('missing',m);continue
        x=bits(i,n);dump(E/'cases'/f'{m:03}.json',x)
        print(m,*[str(z['ref'])+' '+str(z['lib'])[:42]+' '+str(z['value'])[:26]+' '+('LOCK' if z['locked'] else '') for z in x['objects'].values() if z['kind']=='fp'],len(x['related_exclusions']),flush=True)
