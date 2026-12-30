"""Tireligne : regarder, comparer, contrôler et imprimer un plan DXF, quel que soit le métier.

  python atelier.py inspecter fichier.dxf
  python atelier.py textes fichier.dxf [mot]
  python atelier.py voir fichier.dxf image.png [--zone x1 y1 x2 y2] [--calques A,B] [--feuille NOM] [--largeur 1800]
  python atelier.py comparer avant.dxf apres.dxf
  python atelier.py controler fichier.dxf
  python atelier.py pdf fichier.dxf sortie.pdf --feuille NOM
"""
import sys,os,json,argparse,collections,hashlib,tempfile
import numpy as np, ezdxf
from ezdxf import recover,bbox
from ezdxf.addons.drawing import RenderContext,Frontend,config,layout as dlayout
from ezdxf.addons.drawing.backend import Backend
from ezdxf.lldxf.tagwriter import TagCollector
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
UN={0:'non précisée',1:'pouce',2:'pied',4:'mm',5:'cm',6:'m'}
def lire(f):
    d,a=recover.readfile(f);d.filename=os.path.abspath(f);return d
class Trait(Backend):
    def __init__(s): super().__init__();s.l=[];s.p=[];s.tol=1.
    def set_background(s,c):pass
    def clear(s):pass
    def draw_point(s,p,q):pass
    def draw_image(s,i,q):
        import base64,io
        from PIL import Image
        h,w=i.image.shape[:2];m=Image.fromarray(i.image);m.thumbnail((1500,1500));t=io.BytesIO();m.save(t,'PNG')   # bas gauche, bas droite, haut gauche
        s.p.append(([[[v.x,v.y] for v in i.transform.transform_vertices([(0,0),(w,0),(0,h)])]],base64.b64encode(t.getvalue()).decode(),q.layer,1))   # avec les aplats, pour garder l'ordre du dessin
    def draw_line(s,a,b,q): s.l.append((a.x,a.y,b.x,b.y,q.color[:7],q.layer,q.lineweight))
    def draw_solid_lines(s,L,q):
        for a,b in L:s.draw_line(a,b,q)
    def draw_path(s,p,q):
        v=list(p.flattening(s.tol,segments=4))
        for a,b in zip(v,v[1:]):s.draw_line(a,b,q)
    def draw_filled_polygon(s,p,q): s.p.append(([[(v.x,v.y) for v in p.vertices()]],q.color[:7],q.layer))
    def draw_filled_paths(s,P,q): s.p.append(([[(v.x,v.y) for v in p.flattening(s.tol,segments=4)] for p in P],q.color[:7],q.layer))
def papier(L):
    w,h=L.dxf.paper_width,L.dxf.paper_height;return(h,w) if L.dxf.plot_rotation in(1,3) else(w,h)
def scene(f,feuille):
    k=hashlib.md5(f'{os.path.abspath(f)}{os.path.getmtime(f)}{feuille}v3'.encode()).hexdigest();D=os.path.join(tempfile.gettempdir(),'tireligne');os.makedirs(D,exist_ok=True);c=os.path.join(D,k+'.json')
    if os.path.exists(c):
        try: return json.load(open(c))
        except ValueError: pass
    d=lire(f);lay=d.layout(feuille) if feuille else d.modelspace();b=Trait()
    if feuille: b.tol=.05
    else:
        x=[e.dxf.start.x for e in lay.query('LINE')];b.tol=max((np.percentile(x,95)-np.percentile(x,5))/2e4,1e-6) if x else .01
    cf=config.Configuration(background_policy=config.BackgroundPolicy.WHITE,hatching_timeout=3,max_flattening_distance=b.tol)
    Frontend(RenderContext(d),b,config=cf).draw_layout(lay);r=(b.l,b.p);json.dump(r,open(c,'w'));return r
def voir(a):
    from PIL import Image,ImageDraw
    l,p=scene(a.fichier,a.feuille)
    if a.calques: s=set(a.calques.split(','));l=[q for q in l if q[5] in s];p=[q for q in p if q[2] in s]
    if a.zone: x0,y0,x1,y1=a.zone
    else:
        P=np.array([q[:2] for q in l]+[q[2:4] for q in l]) if l else np.array([v for q in p for r in q[0] for v in r]);lo,hi=(P.min(0),P.max(0)) if a.feuille else np.percentile(P,[.3,99.7],axis=0);m=(hi-lo).max()*.03;x0,y0=lo-m;x1,y1=hi+m
    W=a.largeur;z=W/(x1-x0);H=min(int((y1-y0)*z)+1,2600);S=2;im=Image.new('RGB',(W*S,H*S),'white');g=ImageDraw.Draw(im)
    f=lambda x,y:((x-x0)*z*S,(y1-y)*z*S);fonce=lambda c:c if a.feuille or sum(int(c[i:i+2],16)*w for i,w in((1,.3),(3,.59),(5,.11)))<175 else '#%02x%02x%02x'%tuple(int(int(c[i:i+2],16)*.6) for i in(1,3,5))
    def image(o,b,h,t):
        import base64,io
        m=Image.open(io.BytesIO(base64.b64decode(t)));w,k=m.size;(ox,oy),(bx,by),(hx,hy)=f(*o),f(*b),f(*h);ux,uy,vx,vy=(bx-ox)/w,(by-oy)/w,(ox-hx)/k,(oy-hy)/k;n=ux*vy-uy*vx
        if not n: return
        m=m.transform(im.size,Image.AFFINE,(vy/n,-vx/n,(vx*hy-vy*hx)/n,-uy/n,ux/n,(uy*hx-ux*hy)/n),resample=Image.BILINEAR);im.paste(m,(0,0),m)
    for R,c,_,*photo in p:
        if photo: image(*R[0],c);continue
        xs=[v[0] for r in R for v in r];ys=[v[1] for r in R for v in r]
        if not xs or max(xs)<x0 or min(xs)>x1 or max(ys)<y0 or min(ys)>y1: continue
        if len(R)==1:
            if len(R[0])>2:g.polygon([f(*v) for v in R[0]],fill=fonce(c))
        else:
            M=Image.new('1',(1,1));q=[[f(*v) for v in r] for r in R if len(r)>2];bx=[int(min(v[0] for r in q for v in r)) if q else 0,int(min(v[1] for r in q for v in r)) if q else 0];ex=[int(max(v[0] for r in q for v in r))+2 if q else 1,int(max(v[1] for r in q for v in r))+2 if q else 1]
            w,h=ex[0]-bx[0],ex[1]-bx[1]
            if w*h>4e7 or w<1 or h<1: continue
            from PIL import ImageChops
            M=Image.new('1',(w,h))
            for r in q:
                t=Image.new('1',(w,h));ImageDraw.Draw(t).polygon([(v[0]-bx[0],v[1]-bx[1]) for v in r],fill=1);M=ImageChops.logical_xor(M,t)
            im.paste(fonce(c),(bx[0],bx[1]),M)
    for ax,ay,bx,by,c,_,lw in l:
        if max(ax,bx)<x0 or min(ax,bx)>x1 or max(ay,by)<y0 or min(ay,by)>y1: continue
        g.line([f(ax,ay),f(bx,by)],fill=fonce(c),width=max(2,int(lw*z*S)) if a.feuille else 2)
    im.resize((W,H),Image.LANCZOS).save(a.sortie);print(f'{a.sortie} {W}x{H}, zone {x0:.2f} {y0:.2f} {x1:.2f} {y1:.2f}')
def inspecter(a):
    d=lire(a.fichier);ms=d.modelspace();c=collections.defaultdict(collections.Counter)
    for e in ms:c[e.dxf.layer][e.dxftype()]+=1
    print('Unité :',UN.get(d.header.get('$INSUNITS',0),d.header.get('$INSUNITS')),'| objets',len(ms),'| version',d.dxfversion)
    P=[(e.dxf.start.x,e.dxf.start.y) for e in ms.query('LINE')]
    if P: q=np.percentile(P,[0,1,99,100],axis=0);print('Étendue lignes min/1%/99%/max :',np.round(q,2).tolist())
    print('Feuilles :',[(l.name,len(l)) for l in d.layouts if l.name!='Model']);print('Styles de cote :',[s.dxf.name for s in d.dimstyles][:30]);print('Styles de texte :',[s.dxf.name for s in d.styles][:30])
    print('Calques utilisés (nom, couleur, état, contenu) :')
    for n,k in sorted(c.items(),key=lambda x:-sum(x[1].values())):
        l=d.layers.get(n) if n in d.layers else None;print('  ',n,l.color if l else '?','éteint' if l and(l.is_off() or l.is_frozen()) else '',dict(k.most_common(6)))
    vide=[l.dxf.name for l in d.layers if l.dxf.name not in c];print('Calques vides :',len(vide),vide[:40]);b=collections.Counter(e.dxf.name for e in ms.query('INSERT'));print('Blocs placés :',b.most_common(40))
def textes(a):
    d=lire(a.fichier)
    for e in d.modelspace().query('TEXT MTEXT ATTRIB'):
        t=e.plain_text().replace('\n',' / ')
        if not a.mot or a.mot.lower() in t.lower(): p=e.dxf.insert;print(e.dxf.handle,e.dxf.layer,f'({p.x:.2f} {p.y:.2f})',repr(t[:160]))
def empreinte(e):
    """Tout le contenu d'un objet : géométrie, hachures, textes, attributs."""
    r=[]
    for x in TagCollector.dxftags(e):
        if x.code in(5,330,360,100): continue
        v=x.value;r.append((x.code,round(v,6) if isinstance(v,float) else tuple(round(float(q),6) for q in v) if not isinstance(v,(str,int,bytes)) else v))
    return repr(r)
def comparer(a):
    dA,dB=lire(a.fichier),lire(a.sortie);A,B=({e.dxf.handle:e for e in d.modelspace()} for d in(dA,dB))
    contenu=lambda l:collections.Counter(empreinte(e) for e in l)
    for titre,x,y in(('Blocs',{b.name:b for b in dA.blocks if not b.name.lower().startswith(('*model','*paper'))},{b.name:b for b in dB.blocks if not b.name.lower().startswith(('*model','*paper'))}),('Feuilles',{l.name:l for l in dA.layouts if l.name!='Model'},{l.name:l for l in dB.layouts if l.name!='Model'})):
        print(titre,'ajoutés',[n for n in y if n not in x][:20],'| supprimés',[n for n in x if n not in y][:20],'| modifiés',[n for n in x if n in y and contenu(x[n])!=contenu(y[n])][:20])
    for titre,x,y in(('Calques',dA.layers,dB.layers),('Styles de cote',dA.dimstyles,dB.dimstyles),('Styles de texte',dA.styles,dB.styles)):
        f=lambda t:{e.dxf.name:repr(sorted((k,str(v)) for k,v in e.dxfattribs().items() if k not in('handle','owner') and not k.endswith('_handle'))) for e in t};x,y=f(x),f(y)
        print(titre,'ajoutés',[n for n in y if n not in x][:20],'| supprimés',[n for n in x if n not in y][:20],'| modifiés',[n for n in x if n in y and x[n]!=y[n]][:20])
    aj=[B[h] for h in B if h not in A];su=[A[h] for h in A if h not in B];mo=[B[h] for h in B if h in A and empreinte(A[h])!=empreinte(B[h])]
    for n,l in(('Ajoutés',aj),('Supprimés',su),('Modifiés',mo)): print(n,len(l),dict(collections.Counter((e.dxf.layer+' '+e.dxftype()) for e in l).most_common(25)))
def controler(a):
    d=lire(a.fichier);ms=d.modelspace();pb=[];au=d.audit()
    if au.errors:pb.append(f'{len(au.errors)} erreurs de structure DXF')
    if d.header.get('$INSUNITS',0)==0:pb.append('unité du dessin non précisée')
    for e in ms.query('DIMENSION'):
        t=e.dxf.get('text','')
        if t and t not in('<>',' ') and '<>' not in t:
            try:pb.append(f'cote {e.dxf.handle} : texte forcé « {t} », mesure réelle {e.get_measurement():.3f}')
            except Exception:pass
    F=[l for l in d.layouts if l.name!='Model' and len(l)>1]
    if not F:pb.append('aucune feuille de mise en page')
    TX=[]
    for e in ms.query('TEXT MTEXT DIMENSION'):
        try:
            for t in ([e] if e.dxftype()!='DIMENSION' else [x for x in e.virtual_entities() if x.dxftype() in('TEXT','MTEXT')]):
                b=bbox.extents([t]);n=t.plain_text().strip()
                if n and b.has_data:TX.append((b.extmin.x,b.extmin.y,b.extmax.x,b.extmax.y,n,e.dxf.layer.lower()))
        except Exception:pass
    for L in F:
        for v in L.query('VIEWPORT'):
            if v.dxf.id!=1 and v.dxf.height: print(f'Feuille {L.name} : fenêtre {v.dxf.width:.0f} x {v.dxf.height:.0f} mm, échelle dessin 1 unité = {v.dxf.height/v.dxf.view_height:.4f} mm')
        C=[e for e in L.query('INSERT') if e.dxf.name.startswith('TIRELIGNE_')];z=bbox.extents(C) if C else None;W,H=papier(L)
        if z and z.has_data and(z.extmin.x<-.5 or z.extmin.y<-.5 or z.extmax.x>W+.5 or z.extmax.y>H+.5):pb.append(f'feuille {L.name} : le cartouche sort du papier')
        if not C:pb.append(f'feuille {L.name} : pas de cartouche Tireligne (normal sur la feuille d’un autre bureau)')
        for v in L.query('VIEWPORT'):
            if v.dxf.id==1 or not v.dxf.height or not v.dxf.view_height: continue
            k=v.dxf.height/v.dxf.view_height;x,y=v.dxf.center.x,v.dxf.center.y;x0,x1,y0,y1=x-v.dxf.width/2,x+v.dxf.width/2,y-v.dxf.height/2,y+v.dxf.height/2
            if x0<-.5 or y0<-.5 or x1>W+.5 or y1>H+.5:pb.append(f'feuille {L.name} : une fenêtre sort du papier')
            if z and z.has_data and min(x1,z.extmax.x)-max(x0,z.extmin.x)>1 and min(y1,z.extmax.y)-max(y0,z.extmin.y)>1:pb.append(f'feuille {L.name} : une fenêtre passe sous le cartouche')
            if abs(v.dxf.view_direction_vector.x)+abs(v.dxf.view_direction_vector.y)>1e-6: continue
            c=v.dxf.view_center_point;w,h=v.dxf.width/k/2,v.dxf.height/k/2;petit=[e.plain_text()[:20] for e in ms.query('TEXT MTEXT') if (e.dxf.height if e.dxftype()=='TEXT' else e.dxf.char_height)*k<1.75 and abs(e.dxf.insert.x-c.x)<w and abs(e.dxf.insert.y-c.y)<h]
            a0,a1,b0,b1=c.x-w,c.x+w,c.y-h,c.y+h;j=.2/k;gel={n.lower() for n in v.frozen_layers}
            coupe=[t[4][:20] for t in TX if t[5] not in gel and t[0]<a1-j and t[2]>a0+j and t[1]<b1-j and t[3]>b0+j and (t[0]<a0-j or t[2]>a1+j or t[1]<b0-j or t[3]>b1+j)]
            if coupe:pb.append(f'feuille {L.name} : {len(coupe)} textes ou cotes coupés par le bord d’une fenêtre, dont {coupe[:4]}')
            if petit:pb.append(f'feuille {L.name} : {len(petit)} textes sous 1,8 mm une fois imprimés, dont {petit[:4]}')
    for L in [ms]+F:
        T=[]
        for e in L.query('TEXT MTEXT'):
            try:
                b=bbox.extents([e]);
                if b.has_data:T.append((b.extmin.x,b.extmin.y,b.extmax.x,b.extmax.y,e))
            except Exception:pass
        T.sort(key=lambda t:t[0]);n=0
        for i,t in enumerate(T):
            for u in T[i+1:]:
                if u[0]>=t[2]:break
                h=min(t[3],u[3])-max(t[1],u[1])
                if h>.25*min(t[3]-t[1],u[3]-u[1]) and min(t[2],u[2])-u[0]>.1*(t[3]-t[1]):
                    n+=1
                    if n<=12:pb.append(f'textes superposés ({L.name}) : {t[4].plain_text()[:30]!r} / {u[4].plain_text()[:30]!r}')
        if n>12:pb.append(f'... {n} superpositions de textes au total ({L.name})')
    print('\n'.join('À vérifier : '+p for p in pb) or 'Aucun défaut général détecté.');print('Ces contrôles ne jugent ni la technique du métier ni la bonne compréhension de la demande.')
def pdf(a):
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    from ezdxf.addons.drawing.matplotlib import to_matplotlib_path
    from matplotlib.patches import PathPatch
    class Fond(MatplotlibBackend):
        hach=False
        def enter_entity(s,e,p): s.hach=e.dxftype() in('HATCH','MPOLYGON');super().enter_entity(e,p)
        def draw_line(s,a,b,q):
            # Ligne de rappel de longueur nulle : le moteur en ferait un gros point.
            if abs(a.x-b.x)+abs(a.y-b.y)>1e-6: super().draw_line(a,b,q)
        def draw_filled_paths(s,P,q):
            # Lettres : garder le sens d'origine des contours, sinon Ø se remplit à moitié.
            if s.hach: return super().draw_filled_paths(P,q)
            try: s.ax.add_patch(PathPatch(to_matplotlib_path(P,detect_holes=False),color=q.color,linewidth=0,fill=True,zorder=s._get_z()))
            except ValueError: pass
    d=lire(a.fichier);L=d.layout(a.feuille);w,h=papier(L)
    f=plt.figure(figsize=(w/25.4,h/25.4));x=f.add_axes([0,0,1,1]);cf=config.Configuration(background_policy=config.BackgroundPolicy.WHITE,color_policy=config.ColorPolicy.COLOR,hatching_timeout=3,lineweight_scaling=72/25.4,min_lineweight=.09*72/25.4)
    Frontend(RenderContext(d),Fond(x,adjust_figure=False),config=cf).draw_layout(L);x.set_aspect('equal');x.set_xlim(0,w);x.set_ylim(0,h);f.savefig(a.sortie);print(a.sortie,w,'x',h,'mm')
p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);p.add_argument('commande',choices='inspecter textes voir comparer controler pdf'.split());p.add_argument('fichier');p.add_argument('sortie',nargs='?');p.add_argument('--zone',nargs=4,type=float);p.add_argument('--calques');p.add_argument('--feuille');p.add_argument('--largeur',type=int,default=1800)
if __name__=='__main__':
    a=p.parse_args();a.mot=a.sortie;globals()[a.commande](a)
