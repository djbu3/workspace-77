"""SVG heatmaps with editable groups and labels. Rasterize the same SVG using librsvg."""
import ctypes as c,html,json,sys
from analyze import out,data,read,xy,Counter
from pathlib import Path
from itertools import groupby
fig=out/'figures'
fig.mkdir(exist_ok=True)
W=1232;H=940;left=83;right=691;top=150;step=12
C={'ink':'#142839','muted':'#435d72','line':'#d8e1e7','outside':'#3b4453','target':'#99b4c8','contact':'#b15382','conflict':'#cb6526','survives':'#51adb2',
'untested':'#e4e9ee','pending':'#f9dd73','collateral':'#e08b25','pass':'#007e62','recheck':'#623f9b','origin':'#101f30'}
palette=['#192e46','#e40050','#4e24cc','#934000','#006a84','#440429','#3d4a05','#530101']
names=['AutoPilotPi','Doorman · slot','MyKiCad · protoesp','EnvOpenPico 2350','OtterCast Audio V2','IP5328P · power bank','byrantech · keyboard','byrantech · power','PiUPS','murex · carrier','rp-micro','Fluxpad','moco · rd501','moco · sc1']
def render(src,path,scale):
    P=c.c_void_p;I=c.c_int;B=c.c_char_p;D=c.c_double
    cairo=c.CDLL('libcairo.so.2');svg=c.CDLL('librsvg-2.so.2');g=c.CDLL('libgobject-2.0.so.0')
    def fun(lib,name,ret,*args):
        f=getattr(lib,name);f.restype=ret;f.argtypes=args;return f
    pic=fun(svg,'rsvg_handle_new_from_data',P,B,c.c_size_t,P)(src,len(src),None)
    assert pic
    surface=fun(cairo,'cairo_image_surface_create',P,I,I,I)(0,W*scale,H*scale)
    ctx=fun(cairo,'cairo_create',P,P)(surface)
    fun(cairo,'cairo_scale',None,P,D,D)(ctx,scale,scale)
    assert fun(svg,'rsvg_handle_render_cairo',I,P,P)(pic,ctx)
    assert fun(cairo,'cairo_surface_write_to_png',I,P,B)(surface,str(path).encode())==0
    fun(cairo,'cairo_destroy',None,P)(ctx);fun(cairo,'cairo_surface_destroy',None,P)(surface)
    fun(g,'g_object_unref',None,P)(pic)
def grid(q,s):
    if q['status'] in ('outside','reference'):return 'outside' if q['status']=='outside' else 'origin'
    if s==0:
        if q['pair_clear']=='0':return 'target'
        if 'lost' in q['witnesses']:return 'contact'
        if q['witnesses']:return 'conflict'
        return 'survives'
    if q['status']=='witness':return 'untested'
    if q['connectivity']=='0':return 'contact'
    return q['shade']
def stepmm(n):return ('%.3f'%(n/40)).replace('-','−')
def svg_figure(k,t,rs,alt=False):
    num=k+1;title=names[k]+'   /   '+t['ref']+' beside '+t['other']
    opt=f"{t['fully_verified']} verified"+"   ·   "+(t['min_verified_mm']+' mm minimum' if t['min_verified_mm'] else 'no verified site')
    if alt:opt=f"{t['gate_D']} gate passes  ·  {t['fully_verified']} repeated"
    z=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="tt dd" font-family="DejaVu Sans, sans-serif"><title id="tt">{html.escape(title)}</title><desc id="dd">All grid sites. Left shows native necessary tests. Right shows only direct checks. {opt}. The origin is a cross. Outlined cells show the archived proposals.</desc>']
    add=z.append
    def box(x,y,w,h,col,extra=''):add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{C.get(col,col)}" {extra}/>')
    def line(x1,y1,x2,y2,col='line',extra=''):add(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{C.get(col,col)}" {extra}/>')
    def txt(x,y,v,size=14,col='ink',align='start',bold=False,extra=''):
        add(f'<text x="{x}" y="{y}" text-anchor="{align}" fill="{C.get(col,col)}" font-size="{size}" font-weight="{700 if bold else 400}" {extra}>{html.escape(str(v))}</text>')
    def keymark(x,y,index):
        if index==0:
            box(x-5,y-5,10,10,'origin');line(x-4,y,x+4,y,'#fff','stroke-width="2"');line(x,y-4,x,y+4,'#fff','stroke-width="2"')
        else:
            for color,w in [('#fff',4),(palette[index],2)]:
                add(f'<circle cx="{x}" cy="{y}" r="5.3" fill="none" stroke="{color}" stroke-width="{w}"/>')
    def legend(x,y,items):
        for n,(col,name) in enumerate(items):
            px=x+(n%2)*262;py=y+(n//2)*22
            box(px,py-11,13,13,col,'rx="2"');txt(px+21,py,name,13)
    cells={xy(r):r for r in rs}
    chosen=sorted([p for p,r in cells.items() if r['proposals']],key=lambda p:(p!=(0,0),p))
    box(0,0,W,H,'white');add('<g id="heading">')
    txt(36,32,f"PHASE 0B     /     {num:02d} OF 14     /     "+('WAIVER MATCHED' if t['waiver']=='1' else 'UNWAIVED')+('    /    REFERENCE SENSITIVITY' if alt else '    /    PRIMARY • SEE 14B' if k==13 else ''),13,'muted',bold=True)
    txt(36,70,title,27,bold=True)
    txt(W-42,35,'KiCad 9.0.8   ·   0.025 mm grid   ·   41 × 41',14,'muted','end')
    txt(W-42,69,opt,20,'ink','end',True)
    line(35,89,W-35,89);add('</g>')
    for s,X in enumerate([left,right]):
        add('<g id="'+['necessary-tests','whole-board-checks'][s]+'">')
        txt(X,119,['Necessary conditions','Alternate reference' if alt else 'Whole-board verifier'][s],18,bold=True)
        txt(X+492,119,[t['necessary_survivors']+' survive',t['full_drc']+' moves run'][s],15,'muted','end')
        add('<g id="tiles-'+str(s)+'" shape-rendering="crispEdges">')
        for y in range(-20,21):
            i=0
            for color,group in groupby(grid(cells[x,y],s) for x in range(-20,21)):
                n=len(list(group));box(X+i*12,top+(20-y)*12,n*12,12,color);i+=n
        add('</g>')
        for n in range(42):
            x=X+n*12;y=top+n*12
            line(x,top,x,top+492,'white','stroke-opacity=".25" stroke-width=".75"')
            line(X,y,X+492,y,'white','stroke-opacity=".25" stroke-width=".75"')
        box(X,top,492,492,'none','stroke="#a0b2bf"')
        for n in range(-20,21,10):
            x=X+(20+n)*12+6;y=top+(20-n)*12+6
            label={-20:'−0.50',-10:'−0.25',0:'0',10:'0.25',20:'0.50'}[n]
            txt(x,661,label,12,'muted','middle');txt(X-8,y+4,label,12,'muted','end')
            line(x,642,x,647,'muted');line(X-5,y,X,y,'muted')
        txt(X+246,684,'dx (mm)',14,'ink','middle',True)
        txt(0,0,'dy (mm)',14,'ink','middle',True,f'transform="translate({X-56},396) rotate(-90)"')
        add('<g id="method-sites-'+str(s)+'">')
        for idx,(x,y) in enumerate(chosen):
            keymark(X+246+x*12,top+246-y*12,idx)
        add('</g></g>')
    legend(left,714,[('target','Target pair collides'),('contact','Clear, original contact lost'),('conflict','Clear, other collision'),('survives','Survives these tests'),('outside','Outside inset outline'),('origin','Original position')])
    legends=[('pass','Verified twice'+(' · waiver' if t['waiver']=='1' else '')),('collateral','Target cleared, gate failed'),('contact','Contact change or open'),('target','Target persists'),('untested','Witness only, no full DRC'),('outside','Outside inset outline')]
    if any(r['shade']=='pending' for r in rs):legends[-1]=('pending','Awaiting full DRC')
    if any(r['shade']=='recheck' for r in rs):legends[-1]=('recheck','Replay pending or differs')
    if alt:
        legends[0]=('pass','Second and third pass')
        legends[4]=('untested','Ruled out before repeat')
        legends[5]=('recheck','Second pass, third rejection')
    legend(right,714,legends)
    line(35,777,W-35,777);add('<g id="proposals">')
    txt(36,804,'Conventional selections',16,bold=True)
    txt(W-36,804,'Symbols mark the same sites in both panels. Positions in mm (dx, dy).',13,'muted','end')
    dx=(W-72)/len(chosen)
    for idx,(x,y) in enumerate(chosen):
        a=36+idx*dx
        keymark(a+7,832,idx)
        txt(a+22,837,cells[x,y]['proposals'].replace(' ','  '),14,palette[idx],bold=True)
        txt(a+22,861,f'({stepmm(x)}, {stepmm(y)})',14)
    txt(36,894,'I Identity   •   M Minimum L2   •   G Greedy   •   A17 / A42 / A91 Annealing seeds   •   L MILP L1   •   T Tetris rows',14,'muted')
    txt(36,918,'The cross marks (0, 0) and any abstentions. Positive dy is plotted up. The right panel prioritizes connectivity failures.',13,'muted')
    add('</g></svg>')
    return ''.join(z)
def generate():
    results=read(out/'EXHAUSTIVE_RESULTS.csv');points=read(data/'lattice.csv')
    bundle=[]
    for i,t in enumerate(results):
        rows=[r for r in points if r['id']==t['id']]
        assert len(rows)==1681
        svg=svg_figure(i,t,rows)
        base=fig/f'{i+1:02d}'
        base.with_suffix('.svg').write_text(svg+'\n')
        render(svg.encode(),base.with_suffix('.png'),2)
        if '--preview' in sys.argv:render(svg.encode(),out.parent/'work'/f'{i+1:02d}.png',1)
        fields='status witnesses pair_clear connectivity A B C D E verified errors warnings opens changed_pads new_markers reason proposals'.split()
        bundle.append(dict(name=names[i],summary=t,picture=svg,fields=fields,
                           cells=[[r[k] for k in fields] for r in rows]))
    if (data/'sc1.csv').exists():
        # The auxiliary run covers all candidates that survived the native screen.
        second={xy(r):r for r in read(data/'sc1.csv')}
        t=dict(results[-1],full_drc=str(len(second)),gate_D=str(sum(r['second_D']=='1' for r in second.values())),
               fully_verified=str(sum(r['matched_second_third']=='1' for r in second.values())))
        extra=[]
        for q in rows:
            r=dict(q)
            if xy(q) in second:
                v=second[xy(q)];r['status']='checked'
                r['connectivity']='1' if v['opens']==v['changed']=='0' else '0'
                r['shade']='pass' if v['matched_second_third']=='1' else 'recheck' if v['second_D']=='1' else 'collateral'
            elif xy(q)!=(0,0):
                assert r['witnesses']
                r['status']='witness'
            extra.append(r)
        svg=svg_figure(13,t,extra,True)
        (fig/'14b.svg').write_text(svg+'\n')
        render(svg.encode(),fig/'14b.png',2)
        if '--preview' in sys.argv:render(svg.encode(),out.parent/'work/14b.png',1)
        bundle[-1]['second']=list(second.values())
        bundle[-1]['other']=svg
    template=Path(__file__).with_name('viewer.html')
    if template.exists():
        (out/'MOVEMENT_HEATMAPS.html').write_text(template.read_text().replace('/*DATA*/',json.dumps(bundle,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')))
if __name__=='__main__':generate()
