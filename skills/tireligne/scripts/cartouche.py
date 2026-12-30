"""Tireligne : le cartouche et le style de dessin de la personne.

  python cartouche.py etat                          dit quel cartouche et quel profil sont en place
  python cartouche.py editeur [--attendre 540]                    ouvre l'éditeur dans le navigateur ; avec --attendre, range le cartouche dès que la personne l'enregistre
  python cartouche.py langue de                     langue de la page et du cartouche de départ : fr en de it es pt nl pl ro
  python cartouche.py modele depart.json [--ancrage colonne|angle|bande]   écrit le cartouche en place, ou un modèle de départ, à adapter puis à importer
  python cartouche.py apercu image.png [--feuille A3]      montre le cartouche en place, sur une feuille vide
  python cartouche.py style murs=hachure cote=fleche       règle le style des dessins, à la demande de la personne :
        cote=oblique|fleche|point  traits=fin|normal|fort  murs=plein|hachure|gris  texte=2.5|3|3.5  rendu=couleur|noir
  python cartouche.py plus-tard                     la personne préfère dessiner d'abord : ne plus proposer l'accueil
  python cartouche.py importer [fichier.json] [--projet]   range le cartouche enregistré (cherché dans Téléchargements si aucun fichier)
  python cartouche.py feuille A3 depart.dxf [--portrait] [--unite cm] [--echelle 50] [--cotes cm]
        feuille neuve au style de la personne : calques, textes, style de cote ENTREPRISE, cadre. Sans cartouche : le poser à la fin.
  python cartouche.py poser plan.dxf sortie.dxf --feuille A3 [--valeurs valeurs.json] [--zone x y l h]
        pose ou remplace NOTRE cartouche. Format et échelle sont lus dans le dessin. Celui d'un autre bureau n'est jamais touché.

Rangement : dossier « tireligne » du projet s'il existe, sinon « .tireligne » dans le dossier personnel.
valeurs.json, propre au plan : affaire, adresse, titre, phase, niveau, lot, noaffaire, numero, date, indice, dessine, verifie,
  "indices" [{"indice","date","objet","par"}], "logos" {"client": "logo.svg ou .png"}, "noms" {"client": "nom affiché à la place d'un logo"}.
Dans le fichier à importer, "logos" accepte aussi un chemin : {"entreprise": "logo.png"}, à côté du fichier.
Langue hors de cette liste : traduire les "lib" des quatre dispositions, et ajouter au modèle "mots" : {"ind": ["Ind.","Date","Objet","Par"], "prov": ["Logo provisoire","à remplacer par le vôtre"],
  "logo": ["Logo ou nom","à compléter"], "vues": "Selon vues", "allonge": "allongé"}, traduits eux aussi.
Modèle : "arbres" contient une disposition par place. {"d":"v"|"h","c":[...]} empile ou aligne ; "t" taille fixe, "p" part du reste, "cache" case retirée."""
import argparse,base64,hashlib,json,os,re,shutil,sys,tempfile,glob,time
import ezdxf
from ezdxf import path as chemin,colors
from ezdxf.fonts import fonts
MIN=2.5;M=2.6
ICI=os.path.dirname(os.path.abspath(__file__));RES=os.path.join(ICI,'..','assets');PERSO=os.path.join(os.path.expanduser('~'),'.tireligne')
CALQUE='TIRELIGNE-CARTOUCHE';FICHES={'Arial':('arial.ttf','arialbd.ttf'),'Verdana':('verdana.ttf','verdanab.ttf'),'Georgia':('georgia.ttf','georgiab.ttf'),'Century Gothic':('GOTHIC.TTF','GOTHICB.TTF')}
# Textes dessinés par l'outil, communs avec l'éditeur
LANGUES=json.load(open(os.path.join(RES,'langues.json'),encoding='utf-8'))['textes'];mot=lambda k,l:LANGUES[k][l]
MOTS={l:{'prov':[mot('provisoire',l),mot('remplacer',l)],'logo':[mot('logoNom',l),mot('completer',l)],'ind':[mot(k,l) for k in('ind','jour','objet','par')],'vues':mot('vues',l),'allonge':mot('allonge',l)} for l in LANGUES['ind']}
LIBELLES=dict(client='client',partenaire='partenaire',affaire='affaire',adresse='adresse',titre='plan',phase='phase',echelle='ech',format='format',lot='lot',niveau='niveau',noaffaire='noaffaire',dessine='dessine',verifie='verifie',date='jour',numero='num',indice='revision')
DIMS={'colonne':[130,0],'angle':[190,98],'bande':[0,56],'pied':[0,84]};FORMATS={'A0':(1189,841),'A1':(841,594),'A2':(594,420),'A3':(420,297),'A4':(297,210)}
def visible(n): return any(map(visible,n['c'])) if 'c' in n else not n.get('cache')
def garnie(n): return any(map(garnie,n['c'])) if 'c' in n else not n.get('cache') and n['type']!='libre'
def disposer(n,x,y,l,h):
    """Rend les cases visibles (x, y depuis le haut, l, h, case)."""
    if 'c' not in n: return[(x,y,l,h,n)]
    H=n.get('d')=='h';T=l if H else h;E=[e for e in n['c'] if visible(e)];fixe=sum(e.get('t') or 0 for e in E);parts=sum(e.get('p') or 1 for e in E if not e.get('t'));R=min(T/2,8*sum(1 for e in E if not e.get('t') and garnie(e)));k=1 if not fixe else T/fixe if not parts else (T-R)/fixe if fixe>T-R else 1;r=[];o=0   # une case souple garde au moins 8 mm
    for e in E:
        t=e['t']*k if e.get('t') else max(0,T-fixe*k)*(e.get('p') or 1)/parts
        r+=disposer(e,x+o,y,t,h) if H else disposer(e,x,y+o,l,t);o+=t
    return r
def placer(mod,L,H,c=10):
    """Disposition, réduction et zone (x, y bas gauche, l, h) du cartouche pour une feuille de L x H mm."""
    g=max(L,H);k=1.2 if g>1100 else 1 if g>800 else .85 if g>580 else .7 if g>400 else .6;a=mod['ancrage']
    if a!='angle' and H>L or a=='bande' and g<=400: a='pied'
    w,q=(mod.get('dims') or{}).get(a) or DIMS[a];l=min(w*k,L-2*c) if w else L-2*c;h=min(q*k,H-2*c) if q else H-2*c
    return a,k,(L-c-l,c,l,h)
def nom_format(L,H,W=MOTS['fr']):
    a,b=max(L,H),min(L,H)
    for n,(x,y) in FORMATS.items():
        if abs(b-y)<3: return n if abs(a-x)<3 else n+' '+W['allonge'] if a>x else f'{L:.0f} × {H:.0f}'
    return f'{L:.0f} × {H:.0f}'
def echelle(d,feuille,W=MOTS['fr']):
    """Échelles des fenêtres de la feuille, ou None si l'unité du dessin est inconnue."""
    u={4:1,5:10,6:1000,14:100}.get(d.header.get('$INSUNITS',0));V=[v for v in d.layout(feuille).query('VIEWPORT') if v.dxf.id!=1 and v.dxf.height>0 and v.dxf.view_height>0]
    if not u or not V: return None
    S=sorted({round(v.dxf.view_height/v.dxf.height*u,2) for v in V});return W['vues'] if len(S)>2 else ', '.join(f'1/{x:g}' if x>=1 else f'{1/x:g}/1' for x in S)
def largeur(t,h,police): return fonts.make_font(police,h).text_width(t)
def ajuster(t,l,h,H,police):
    """Coupe en lignes, puis réduit le texte jusqu'à ce qu'il tienne. Jamais sous MIN."""
    while True:
        L=[]
        for par in t.split('\n'):
            c=''
            for m in par.split():
                e=(c+' '+m).strip()
                if c and largeur(e,H,police)>l: L.append(c);c=m
                else: c=e
            L.append(c)
        tient=all(largeur(x,H,police)<=l+.01 for x in L) and len(L)*H*1.55-H*.55<=h+.01
        if H<=MIN and not tient: print('ATTENTION, texte trop long pour sa case :',t.replace('\n',' '))
        if H<=MIN or tient: return L,H
        H=max(MIN,H*.94)
def rgb(c): c=c.lstrip('#');return tuple(int(c[i:i+2],16) for i in(0,2,4))
def logo_svg(f):
    """Contours d'un logo SVG : [(Path, couleur ou None)], y vers le bas."""
    from fontTools.svgLib.path import SVGPath
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    import xml.etree.ElementTree as ET
    s=open(f,encoding='utf-8-sig').read()
    if re.search(r'<!ENTITY|<(text|image|use|symbol|mask|filter|pattern|foreignObject|linearGradient|radialGradient)[\s>]',s): raise SystemExit(f'Ce logo SVG contient des textes ou des effets : le convertir en PNG. {f}')
    s=re.sub(r'<!DOCTYPE[^>]*>','',s);R=ET.fromstring(s);o=[];coul={m.group(1):m.group(2) for m in re.finditer(r'\.([\w-]+)\s*\{[^}]*?fill:\s*(#[0-9a-fA-F]{3,6})',s)}
    def matrice(t):
        from ezdxf.math import Matrix44;import math
        m=Matrix44()
        for n,a in re.findall(r'(\w+)\s*\(([^)]*)\)',t or ''):
            v=[float(x) for x in re.findall(r'[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?',a)]
            if n=='matrix': a,b,c,d,e,f=v
            elif n=='translate': a,b,c,d,e,f=1,0,0,1,v[0],v[1] if len(v)>1 else 0
            elif n=='scale': a,b,c,d,e,f=v[0],0,0,v[-1],0,0
            elif n=='rotate': k,z=math.cos(math.radians(v[0])),math.sin(math.radians(v[0]));x,y=v[1:3] if len(v)>2 else(0,0);a,b,c,d,e,f=k,z,-z,k,x-k*x+z*y,y-z*x-k*y
            elif n in('skewX','skewY'): z=math.tan(math.radians(v[0]));a,b,c,d,e,f=(1,0,z,1,0,0) if n=='skewX' else(1,z,0,1,0,0)
            else: raise SystemExit(f'Logo SVG non pris en charge ({n}) : le convertir en PNG.')
            m=Matrix44([a,b,0,0,c,d,0,0,0,0,1,0,e,f,0,1])@m   # la dernière écrite s'applique d'abord
        return m
    def visite(e,c,mp):
        mp=matrice(e.get('transform'))@mp
        c=e.get('fill') or(re.search(r'fill:\s*(#[0-9a-fA-F]{3,6}|none)',e.get('style','')) or[None,None])[1] or coul.get(e.get('class','')) or c
        t=e.tag.split('}')[-1]
        if t in('defs','clipPath','mask','title','desc'): return
        if t in('path','rect','circle','ellipse','polygon'):
            if c=='none': return
            g=ET.Element('svg');q=ET.SubElement(g,t,{k:v for k,v in e.attrib.items() if k!='transform'});p=DecomposingRecordingPen({});S=SVGPath();S.root=g;S.draw(p);P=None
            for op,a in p.value:
                if op=='moveTo': P=chemin.Path(a[0]) if P is None else(P.move_to(a[0]) or P)
                elif op=='lineTo': P.line_to(a[0])
                elif op=='curveTo': P.curve4_to(a[2],a[0],a[1])
                elif op=='qCurveTo': P.curve3_to(a[1],a[0])
            if P: o.append((P.transform(mp),c if c and re.match(r'#[0-9a-fA-F]{6}$',c) else None))
        for x in e: visite(x,c,mp)
    from ezdxf.math import Matrix44
    visite(R,None,Matrix44());return o
def papier(L):
    """Largeur et hauteur de la feuille telle qu'on la voit, rotation d'impression comprise."""
    w,h=L.dxf.paper_width,L.dxf.paper_height;return(h,w) if L.dxf.plot_rotation in(1,3) else(w,h)
def nom_bloc(feuille): return 'TIRELIGNE_'+re.sub(r'[^A-Za-z0-9_-]','_',feuille)+'_'+format(sum((i+1)*ord(c) for i,c in enumerate(feuille))%65536,'04X')
def poser(d,feuille,mod,val,zone=None,sortie='.'):
    """Pose le cartouche. Les logos de val sont des chemins absolus ; une image est copiée à côté du DXF rendu (sortie)."""
    global MIN
    W={**MOTS.get(mod.get('langue'),MOTS['fr']),**(mod.get('mots') or{})};BLOC=nom_bloc(feuille)
    L=d.layout(feuille);LF,HF=papier(L);a,k0,z=placer(mod,LF,HF)
    if zone: k0,z=1,zone
    place,disp=z,a
    arbre=(mod.get('arbres') or{}).get(a) or mod['arbre'];MIN=max(2.5,1.8/k0);x0,y0,l,h=z;l/=k0;h/=k0;val={**val,'format':nom_format(LF,HF,W),'echelle':echelle(d,feuille,W) or val.get('echelle','')};C=mod['couleurs'];pol=mod.get('police','Arial');F=FICHES[pol];SN='Tireligne-'+pol.replace(' ','-');SG=SN+'-Gras'
    # Une feuille a son propre bloc : changer l'un ne touche ni les autres feuilles, ni le cartouche d'un autre bureau.
    for e in [e for e in L.query('INSERT') if e.dxf.name==BLOC]: L.delete_entity(e)
    if BLOC in d.blocks:
        if any(e.dxf.name==BLOC for l in d.layouts for e in l.query('INSERT')): raise SystemExit(f'Le bloc {BLOC} sert déjà sur une autre feuille : rien n’a été modifié.')
        d.blocks.delete_block(BLOC,safe=False)
    if CALQUE not in d.layers: d.layers.add(CALQUE)
    for n,f in((SN,F[0]),(SG,F[1])):
        if n in d.styles: d.styles.get(n).dxf.font=f
        else: d.styles.add(n,font=f)
    B=d.blocks.new(BLOC);A=lambda c,**k:{'layer':CALQUE,'true_color':colors.rgb2int(rgb(c)),**k};Y=lambda y:h-y
    def texte(t,x,y,H,c,gras=False,al='g'):
        if mod.get('police')=='Century Gothic': t=t.translate(str.maketrans('șțȘȚ','şţŞŢ'))   # lettres roumaines absentes de cette police
        B.add_text(t,height=H,dxfattribs=A(c,style=SG if gras else SN)).set_placement((x,Y(y)),align=ezdxf.enums.TextEntityAlignment[{'g':'LEFT','c':'CENTER','d':'RIGHT'}[al]])
    def trait(a,b,ep): B.add_line((a[0],Y(a[1])),(b[0],Y(b[1])),dxfattribs=A(C['trait'],lineweight=ep))
    def rempli(P,c):
        g=B.add_hatch(dxfattribs=A(c))
        for p in P:
            for s in p.sub_paths() if p.has_sub_paths else[p]: g.paths.add_polyline_path([(v.x,v.y) for v in s.flattening(.02)],is_closed=True)
    def fond(x,y,w,k,c): rempli([chemin.from_vertices([(x,Y(y)),(x+w,Y(y)),(x+w,Y(y+k)),(x,Y(y+k))],close=True)],c)
    def logo(x,y,w,k,f,c):
        from ezdxf.math import Matrix44
        if f.lower().endswith('.svg'):
            P=logo_svg(f);bb=chemin.bbox([p for p,_ in P]);e=min(w/bb.size.x,k/bb.size.y);m=Matrix44.translate(-bb.center.x,-bb.center.y,0)@Matrix44.scale(e,-e,1)@Matrix44.translate(x+w/2,Y(y+k/2),0)
            for p,q in P: rempli([p.transform(m)],q or c)
        else:
            from PIL import Image
            iw,ih=Image.open(f).size;e=min(w/iw,k/ih);g=f'logo-{hashlib.sha256(open(f,"rb").read()).hexdigest()[:12]}{os.path.splitext(f)[1].lower()}';c=os.path.join(sortie,g)   # nom tiré du contenu : n'écrase jamais une autre image
            if not os.path.exists(c): shutil.copyfile(f,c)
            if not d.query('IMAGE') and not any(b.query('IMAGE') for b in d.blocks): d.set_raster_variables(frame=0,quality=1,units='mm')
            i=d.add_image_def(g,size_in_pixel=(iw,ih));B.add_image(i,insert=(x+(w-iw*e)/2,Y(y+(k+ih*e)/2)),size_in_units=(iw*e,ih*e),dxfattribs={'layer':CALQUE})
    for x,y,w,k,n in disposer(arbre,0,0,l,h):
        f=n.get('fond');clair=f in('accent','encre');enc='#ffffff' if clair else C['encre'];sec='#ffffff' if clair else C['second']
        if f and k>0: fond(x,y,w,k,C[f])
        t=n['type'];i=w-2*M
        if t=='logo':
            s=(val.get('logos') or{}).get(n['champ']);yy=y+M
            if n.get('lib'): texte(n['lib'],x+M,yy+MIN,MIN,sec);yy+=MIN+M
            if s: logo(x+M,yy,i,y+k-M-yy,s,enc)
            elif (val.get('noms') or{}).get(n['champ']):
                S,H=ajuster(val['noms'][n['champ']],i,y+k-M-yy,(n.get('h') or 4.5),F[1]);o=max(0,(y+k-M-yy-(len(S)*H*1.55-H*.55))/2)
                for j,z in enumerate(S): texte(z,x+M,yy+o+H+j*H*1.55,H,enc,True)
            else:
                # logo provisoire : la marque Tireligne en gris, et la mention
                m=W['prov'] if n['champ']=='entreprise' else W['logo'];b=y+k-M;q=b-MIN*3.1-M-yy
                if n['champ']=='entreprise' and q>6: logo(x+M,yy+1,i,q-1,os.path.join(RES,'logo.svg'),'#9aa7b5' if not clair else '#ffffff')
                for j,z in enumerate(m): texte(z,x+w/2,b-MIN*1.6*(1-j),MIN,sec,False,'c')
        elif t=='indices':
            I=val.get('indices') or[];g=[a*MIN/2.5 for a in n.get('colonnes',[12,24,0,18])];g=[a or w-sum(g) for a in g];T=W['ind'];q=7;nb=int((k+.01)//q);R=[T]+[[r.get(a,'') for a in('indice','date','objet','par')] for r in I[-(nb-1):]]
            for j in range(nb):
                xx=x;yy=y+j*q
                for c,a in enumerate(g):
                    if j<len(R) and R[j][c]:
                        z=R[j][c]
                        while largeur(z,MIN,F[0])>a-2*1.6 and len(z)>2: z=z[:-2].rstrip()+'…'
                        texte(z,xx+1.6,yy+4.8,MIN,sec if j==0 else enc,c==0 and j>0)
                    if c: trait((xx,yy),(xx,yy+q),13)
                    xx+=a
                trait((x,yy+q),(x+w,yy+q),13)
        elif t=='champ':
            v=str(val.get(n['champ'],n.get('txt','')) or '');yy=y+M;al=n.get('al','g');xx={'g':x+M,'c':x+w/2,'d':x+w-M}[al]
            if n.get('lib'): texte(n['lib'],xx,yy+MIN,MIN,sec,False,al);yy+=MIN+M*.85
            if v:
                S,H=ajuster(v,i,y+k-M*.5-yy,(n.get('h') or 3.5),F[1 if n.get('gras') else 0])
                o=0 if n.get('lib') else max(0,(y+k-M-yy-(len(S)*H*1.55-H*.55))/2)
                for j,z in enumerate(S): texte(z,xx,yy+o+H+j*H*1.55,H,enc,n.get('gras'),al)
        if y>.01: trait((x,y),(x+w,y),18)
        if x>.01: trait((x,y),(x,y+k),18)
    for a,b in(((0,0),(l,0)),((l,0),(l,h)),((l,h),(0,h)),((0,h),(0,0))): trait(a,b,50)
    L.add_blockref(BLOC,(x0,y0),dxfattribs={'layer':CALQUE,'xscale':k0,'yscale':k0,'zscale':k0});return disp,place,val['format'],val['echelle']
# Propres à chaque plan : jamais repris du fichier de l'éditeur, où ce sont des exemples
PLAN=('titre','affaire','adresse','phase','niveau','noaffaire','echelle','format','date','numero','indice','indices')
def J(f): return json.load(open(f,encoding='utf-8-sig'))
def trouver(nom):
    """Fichier de réglages : celui du projet, sinon celui de la personne."""
    for d in(os.path.join(os.getcwd(),'tireligne'),PERSO):
        if os.path.isfile(os.path.join(d,nom)): return os.path.join(d,nom)
def logo_lisible(u):
    """Ouvre vraiment le logo, pour refuser une image abîmée avant qu'elle ne remplace un bon réglage."""
    import io,warnings
    from PIL import Image
    t,b=u.split(',',1)
    try:
        b=base64.b64decode(b,validate=True)
        if len(b)>3e6: raise ValueError
        if 'svg' in t:
            with tempfile.TemporaryDirectory() as d:
                f=os.path.join(d,'l.svg');open(f,'wb').write(b)
                if not logo_svg(f): raise ValueError
        else:
            with warnings.catch_warnings():
                warnings.simplefilter('error');i=Image.open(io.BytesIO(b));i.load()
    except(Exception,SystemExit): raise ValueError('logo illisible, choisir une autre image')
STYLES={'cote':('oblique','fleche','point'),'traits':('fin','normal','fort'),'murs':('plein','hachure','gris'),'texte':('2.5','3','3.5'),'rendu':('couleur','noir')}
nombre=lambda x,a,b:type(x) in(int,float) and a<=x<=b
def verifier(j):
    """Refuse un cartouche abîmé avant de l'enregistrer. Rend la raison, ou None."""
    def case(n,p=0):
        if not isinstance(n,dict) or p>12 or any(k in n and not nombre(n[k],.01,1200) for k in('t','p','h')): raise ValueError('une case a une taille impossible')
        if 'c' in n:
            if n.get('d') not in('v','h') or not isinstance(n['c'],list) or not 0<len(n['c'])<=40: raise ValueError('une rangée de cases est abîmée')
            return sum(case(e,p+1) for e in n['c'])
        if n.get('type') not in('champ','logo','indices','libre') or n.get('fond') not in(None,'','clair','accent','encre') or n.get('al','g') not in('g','c','d') or not isinstance(n.get('champ',''),str) or n['type'] in('champ','logo') and not n.get('champ'): raise ValueError('une case est inconnue')
        return 1
    try:
        m,v=j['modele'],j['valeurs']
        if m.get('ancrage') not in('colonne','angle','bande') or m.get('police','Arial') not in FICHES or m.get('langue','fr') not in MOTS or set(m['arbres'])!={'colonne','angle','bande','pied'}: raise ValueError('modèle inconnu')
        if any(k not in MOTS['fr'] or type(x) is not type(MOTS['fr'][k]) or(len(x)!=len(MOTS['fr'][k]) or not all(isinstance(y,str) and len(y)<=60 for y in x) if isinstance(x,list) else len(x)>60) for k,x in(m.get('mots') or{}).items()): raise ValueError('mots traduits invalides')
        if any(case(a)>120 for a in m['arbres'].values()): raise ValueError('trop de cases')
        if any(k not in STYLES or str(x) not in STYLES[k] for k,x in(m.get('style') or{}).items()): raise ValueError('style de dessin inconnu')
        if any(k not in DIMS or not isinstance(x,list) or len(x)!=2 or not all(nombre(y,0,1200) for y in x) for k,x in(m.get('dims') or{}).items()): raise ValueError('dimensions impossibles')
        if not all(re.fullmatch(r'#[0-9a-fA-F]{6}',m['couleurs'][k]) for k in('encre','accent','second','clair','trait')): raise ValueError('couleur invalide')
        for k,x in(v.get('logos') or{}).items():
            if not re.fullmatch(r'\w{1,40}',k) or not re.match(r'data:image/(svg\+xml|png|jpeg);base64,[A-Za-z0-9+/=]+$',x or ''): raise ValueError('logo invalide')
            logo_lisible(x)
        if not all(isinstance(x,str) for k,x in v.items() if k not in('logos','noms','indices')): raise ValueError('texte invalide')
    except(KeyError,TypeError,AttributeError,ValueError) as e: return str(e) if type(e) is ValueError else 'fichier incomplet'
def reglage():
    j,f=lire_reglage();y=trouver('style.json')
    if y:
        s=J(y)
        if not isinstance(s,dict) or any(k not in STYLES or x not in STYLES[k] for k,x in s.items()): raise SystemExit(f'Style illisible : {y}')
        j['modele']['style']={**(j['modele'].get('style') or{}),**s}
    return j,f
def lire_reglage():
    """Cartouche en place, ou modèle de départ."""
    f=trouver('cartouche.json')
    if f:
        j=J(f);e=verifier(j)
        if e: raise SystemExit(f'Cartouche illisible ({e}) : {f}')
        return j,f
    l=langue();return{'modele':traduire(J(os.path.join(RES,'modeles','colonne.json')),l),'valeurs':{'entreprise':mot('entreprise',l),'coordonnees':mot('contact',l)}},None
def langue():
    f=os.path.join(PERSO,'langue')
    try: l=open(f,encoding='utf-8').read().strip()
    except OSError: l=''
    return l if l in MOTS else 'en'
def traduire(m,l):
    """Intitulés d'un modèle de départ, livré en français."""
    def v(n):
        if 'c' in n:
            for e in n['c']: v(e)
        elif n.get('lib') and n.get('champ') in LIBELLES: n['lib']=mot('ind' if n['lib']==mot('ind','fr') else LIBELLES[n['champ']],l)
    for a in m['arbres'].values(): v(a)
    m['langue']=l;return m
def valeurs(j,plan,base,tmp):
    """Valeurs de l'entreprise, puis celles du plan. Chaque logo devient un fichier au chemin absolu."""
    v={k:x for k,x in j['valeurs'].items() if x not in('',None) and k not in PLAN};logos={}
    for k,u in(v.pop('logos',None) or{}).items():
        m=re.match(r'data:image/(svg\+xml|png|jpeg);base64,(.+)$',u,re.S);f=os.path.join(tmp,f"logo_{k}."+{'svg+xml':'svg','png':'png','jpeg':'jpg'}[m[1]]);open(f,'wb').write(base64.b64decode(m[2]));logos[k]=f
    for k,f in(plan.get('logos') or{}).items():
        f=os.path.abspath(os.path.join(base,f))
        if not os.path.isfile(f): raise SystemExit(f'Logo introuvable : {f}')
        logos[k]=f
    n={**(v.pop('noms',None) or{}),**(plan.get('noms') or{})};return{'indices':[],**v,**{k:x for k,x in plan.items() if k not in('logos','noms')},'logos':logos,'noms':n}
def style(d,m,unite='mm',ech=1,cotes=None):
    """Calques, textes et cotes au style de la personne. ech et unite règlent la taille des cotes dessinées dans l'objet."""
    y={'cote':'oblique','traits':'normal','murs':'plein','texte':'2.5','rendu':'couleur',**(m.get('style') or{})};e={'fin':.7,'normal':1,'fort':1.45}[y['traits']];C=m['couleurs'];noir=y['rendu']=='noir'
    ep=lambda v:min((13,15,18,20,25,30,35,40,50,53,60,70,80,90,100),key=lambda q:abs(q-v*e));T='#111111' if noir else C['encre'];A='#111111' if noir else C['accent'];u={'mm':1,'cm':10,'m':1000}
    for n,v,c in(('COUPE',50,T),('VU',25,T),('FIN',13,T),('HACHURES',13,T),('COTES',18,A),('AXES',18,A),('TEXTES',18,T)): d.layers.add(n,true_color=int(c[1:],16),lineweight=ep(v))
    d.styles.get('Standard').dxf.font=FICHES[m.get('police','Arial')][0];d.styles.add('ENTREPRISE',font=FICHES[m.get('police','Arial')][0]);s=d.dimstyles.duplicate_entry('Standard','ENTREPRISE');s.dxf.dimtxsty='ENTREPRISE';cotes=cotes or unite
    for k,v in dict(dimtxt=float(y['texte']),dimasz=2.5,dimexo=1.5,dimexe=1.5,dimgap=.8,dimtad=1,dimtih=0,dimtoh=0,dimdec=2 if cotes=='m' else 1 if cotes=='cm' else 0,dimzin=0 if cotes=='m' else 8,dimdsep=46 if m.get('langue')=='en' else 44,dimscale=ech/u[unite],dimtsz=0,dimclrd=256,dimclre=256,dimclrt=256,dimlfac=u[unite]/u[cotes]).items(): s.dxf.set(k,v)
    from ezdxf.render import arrows
    b={'oblique':arrows.ARROWS.architectural_tick,'fleche':arrows.ARROWS.closed_filled,'point':arrows.ARROWS.dot_small}[y['cote']];s.set_arrows(blk=b,blk1=b,blk2=b)
def c_etat(a):
    f=trouver('cartouche.json');p=trouver('profil.md')
    if not f and not os.path.exists(os.path.join(PERSO,'accueil-fait')): print('PREMIÈRE UTILISATION : faire l’accueil décrit dans SKILL.md.')
    print('Cartouche :',f or 'AUCUN, proposer « editeur »');print('Profil de dessin :',p or 'aucun')
    j,_=reglage();m,v=j['modele'],j['valeurs']
    if f: print('Entreprise :',(v.get('entreprise') or 'sans nom').replace('\n',' '),'| logo :','oui' if(v.get('logos') or{}).get('entreprise') else 'non, provisoire','| langue :',m.get('langue','fr'))
    print('Style du dessin :',{'cote':'oblique','traits':'normal','murs':'plein','texte':'2.5','rendu':'couleur',**(m.get('style') or{})})
def telecharges(): return [x for d in('Downloads','Téléchargements') for x in glob.glob(os.path.join(os.path.expanduser('~'),d,'tireligne-cartouche*.json'))]
def c_style(a):
    s={}
    for x in a.choix:
        k,_,v=x.partition('=')
        if k not in STYLES or v not in STYLES[k]: raise SystemExit(f'« {x} » inconnu. Choix : '+' ; '.join(f'{k}='+'|'.join(q) for k,q in STYLES.items()))
        s[k]=v
    f=trouver('style.json') or os.path.join(PERSO,'style.json');s={**(J(f) if os.path.exists(f) else{}),**s};os.makedirs(os.path.dirname(f),exist_ok=True)
    with open(f,'w',encoding='utf-8') as o: json.dump(s,o)
    print('Style du dessin enregistré :',s)
def c_langue(a):
    os.makedirs(PERSO,exist_ok=True);open(os.path.join(PERSO,'langue'),'w',encoding='utf-8').write(a.code);print('Langue :',a.code)
def c_plus_tard(a):
    os.makedirs(PERSO,exist_ok=True);open(os.path.join(PERSO,'accueil-fait'),'w').close();print('Noté. Le cartouche provisoire sera utilisé.')
def c_modele(a):
    j,ou=lire_reglage()
    if a.ancrage and not ou: j['modele']=traduire(J(os.path.join(RES,'modeles',a.ancrage+'.json')),langue())
    elif a.ancrage: j['modele']['ancrage']=a.ancrage
    if os.path.exists(a.sortie): raise SystemExit(f'{a.sortie} existe déjà : choisir un autre nom.')
    os.makedirs(os.path.dirname(os.path.abspath(a.sortie)),exist_ok=True)
    with open(a.sortie,'w',encoding='utf-8') as o: json.dump({'version':1,**j},o,ensure_ascii=False,indent=1)
    print(a.sortie,'écrit. L’adapter, puis : cartouche.py importer',a.sortie)
def c_apercu(a):
    import subprocess
    with tempfile.TemporaryDirectory() as t:
        b,p=os.path.join(t,'b.dxf'),os.path.join(t,'p.dxf')
        for c in(['cartouche.py','feuille',a.feuille,b],['cartouche.py','poser',b,p,'--feuille',a.feuille],['atelier.py','voir',p,a.image,'--feuille',a.feuille]):
            x=subprocess.run([sys.executable,os.path.join(ICI,c[0]),*c[1:]],capture_output=True,text=True,encoding='utf-8',env={**os.environ,'PYTHONIOENCODING':'utf-8'})
            if x.returncode: raise SystemExit(x.stdout+x.stderr)
            for l in x.stdout.splitlines():
                if l.startswith('ATTENTION'): print(l)
    print('Aperçu :',os.path.abspath(a.image))
def c_editeur(a):
    debut=time.time()
    import webbrowser;j,f=lire_reglage();h=open(os.path.join(RES,'editeur.html'),encoding='utf-8').read();b='<script id="donnees" type="application/json">null</script>'
    if f: h=h.replace(b,b.replace('null',json.dumps(j,ensure_ascii=False).replace('<','\\u003c')),1)
    h=h.replace('<html lang="fr">',f'<html lang="{langue()}" data-langue="{langue()}">',1)
    os.makedirs(PERSO,exist_ok=True);s=os.path.join(PERSO,'editeur.html');open(s,'w',encoding='utf-8').write(h);u='file:///'+s.replace(os.sep,'/').lstrip('/').replace(' ','%20')
    try: ok=webbrowser.open(u)
    except Exception: ok=False
    print('Éditeur ouvert dans le navigateur.' if ok else 'Ouvrir ce fichier d’un double-clic :',s);print('Ensuite, la personne clique sur Enregistrer, puis lancer : cartouche.py importer' if not a.attendre else 'J’attends que la personne clique sur Enregistrer...',flush=True)
    while a.attendre and time.time()-debut<a.attendre:
        N=[x for x in telecharges() if os.path.getmtime(x)>=debut]
        if N:
            time.sleep(1);a.fichier=max(N,key=os.path.getmtime);a.projet=bool(f) and not os.path.samefile(os.path.dirname(f),PERSO);return c_importer(a)
        time.sleep(1)
    if a.attendre: print('Rien reçu pour l’instant. La page reste ouverte : quand la personne dit que c’est fait, lancer cartouche.py importer')
def c_importer(a):
    f=a.fichier
    if not f:
        T=telecharges()
        if not T: raise SystemExit('Aucun fichier tireligne-cartouche.json dans Téléchargements. Demander où il a été enregistré.')
        f=max(T,key=os.path.getmtime)
    try: j=J(f)
    except(OSError,ValueError): raise SystemExit(f'Fichier illisible : {f}')
    try:
        for k,x in(j['valeurs'].get('logos') or{}).items():
            if x and not x.startswith('data:'):
                q=os.path.join(os.path.dirname(os.path.abspath(f)),x);t={'.png':'png','.jpg':'jpeg','.jpeg':'jpeg','.svg':'svg+xml'}.get(os.path.splitext(x)[1].lower())
                if not t or not os.path.isfile(q): raise SystemExit(f'Logo introuvable, ou ni PNG, ni JPG, ni SVG : {q}')
                j['valeurs']['logos'][k]=f'data:image/{t};base64,'+base64.b64encode(open(q,'rb').read()).decode()
    except(KeyError,TypeError,AttributeError): pass
    e=verifier(j) if isinstance(j,dict) else 'fichier incomplet'
    if e: raise SystemExit(f'Cartouche refusé ({e}) : {f}')
    j['valeurs']={k:x for k,x in j['valeurs'].items() if k not in PLAN};d=os.path.join(os.getcwd(),'tireligne') if a.projet else PERSO;os.makedirs(d,exist_ok=True);c=os.path.join(d,'cartouche.json')
    if os.path.exists(c): shutil.copyfile(c,os.path.join(d,'cartouche-precedent.json'))
    with open(c+'.tmp','w',encoding='utf-8') as o: json.dump(j,o,ensure_ascii=False)
    os.replace(c+'.tmp',c);print(f'Cartouche importé depuis {f}, du',time.strftime('%d/%m/%Y %H:%M',time.localtime(os.path.getmtime(f))));c_etat(a)
def c_feuille(a):
    j,_=reglage();L,H=FORMATS[a.format]
    if a.portrait: L,H=H,L
    d=ezdxf.new('R2010');d.header['$INSUNITS']={'mm':4,'cm':5,'m':6}[a.unite];p=d.layout('Layout1');p.page_setup(size=(L,H),margins=(0,0,0,0),units='mm')
    for v in list(p.query('VIEWPORT')):
        if v.dxf.id!=1: p.delete_entity(v)
    style(d,j['modele'],a.unite,a.echelle,a.cotes);d.layers.add('CADRE',lineweight=50);d.layers.add('FENETRES').dxf.plot=0;p.add_lwpolyline([(10,10),(L-10,10),(L-10,H-10),(10,H-10)],close=True,dxfattribs={'layer':'CADRE'});d.layouts.rename('Layout1',a.format);d.saveas(a.sortie)
    q,k,z=placer(j['modele'],L,H);print(f'{a.sortie} : feuille « {a.format} » {L} x {H} mm, cadre à 10 mm.');print(f'Place du cartouche ({q}) : x {z[0]:.0f} à {z[0]+z[2]:.0f}, y {z[1]:.0f} à {z[1]+z[3]:.0f} mm. Garder cette zone vide.');print(f'1 mm de papier = {a.echelle/{"mm":1,"cm":10,"m":1000}[a.unite]:g} {a.unite} dans l’objet, au 1/{a.echelle:g}. Style de cote ENTREPRISE réglé pour cette échelle.')
def c_poser(a):
    if os.path.exists(a.sortie) and os.path.samefile(a.plan,a.sortie): raise SystemExit('Le plan de départ et la sortie sont le même fichier : choisir une autre sortie, pour ne rien écraser.')
    d=ezdxf.readfile(a.plan);F=[l.name for l in d.layouts if l.name!='Model'];f=a.feuille or(F[0] if len(F)==1 else None)
    if f not in F: raise SystemExit(f'Préciser --feuille parmi : {F}')
    j,ou=reglage();p=J(a.valeurs) if a.valeurs else{};s=os.path.dirname(os.path.abspath(a.sortie));os.makedirs(s,exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        v=valeurs(j,p,os.path.dirname(os.path.abspath(a.valeurs)) if a.valeurs else s,t);R=poser(d,f,j['modele'],v,a.zone,s);d.saveas(a.sortie)
    print('Cartouche posé :',R[0],'| zone',[round(v,1) for v in R[1]],'| format',R[2],'| échelle',R[3] or 'INCONNUE : régler $INSUNITS et la fenêtre')
    if not ou: print('Cartouche provisoire : la personne n’a pas encore créé le sien.')
def main():
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception: pass
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);s=p.add_subparsers(dest='c',required=True);s.add_parser('etat');s.add_parser('plus-tard');s.add_parser('langue').add_argument('code',choices=list(MOTS));s.add_parser('style').add_argument('choix',nargs='+');q=s.add_parser('editeur');q.add_argument('--attendre',type=int,default=0)
    q=s.add_parser('modele');q.add_argument('sortie');q.add_argument('--ancrage',choices=('colonne','angle','bande'))
    q=s.add_parser('apercu');q.add_argument('image');q.add_argument('--feuille',choices=list(FORMATS),default='A3')
    q=s.add_parser('importer');q.add_argument('fichier',nargs='?');q.add_argument('--projet',action='store_true')
    q=s.add_parser('feuille');q.add_argument('format',choices=list(FORMATS));q.add_argument('sortie');q.add_argument('--portrait',action='store_true');q.add_argument('--unite',choices=('mm','cm','m'),default='cm');q.add_argument('--echelle',type=float,default=50);q.add_argument('--cotes',choices=('mm','cm','m'))
    q=s.add_parser('poser');q.add_argument('plan');q.add_argument('sortie');q.add_argument('--feuille');q.add_argument('--valeurs');q.add_argument('--zone',nargs=4,type=float)
    a=p.parse_args();globals()['c_'+a.c.replace('-','_')](a)
if __name__=='__main__': main()
