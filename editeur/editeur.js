'use strict';
/* Éditeur de cartouche : tout se manipule sur le cartouche. mod.arbres contient une disposition par place ; une case retirée est seulement masquée (cache). */
const $=i=>document.getElementById(i),esc=t=>String(t??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]),copie=o=>JSON.parse(JSON.stringify(o)),MINI=8;
const D={modeles};
let mod,val,sel=null,mode='c',fmt='A3',ori='',zoom=1,cible='',avant=[],apres=[],cleP='',tP=0,P,K=1,vL,vH,cases=[],groupes=[],tire=null;
/* Remplis à chaque plan, jamais saisis ici */
const AUTO={titre:'demande',affaire:'projet',adresse:'projet',phase:'projet',niveau:'demande',noaffaire:'projet',echelle:'echelle',format:'taille',date:'date',numero:'numero',indice:'indice',indices:'indices',legende:'legende'};
const NOMS={'logo:entreprise':'logo','champ:entreprise':'societe','champ:coordonnees':'coordonnees','libre:legende':'libre','indices:indices':'tableau'};
const ident=n=>n.type+':'+(n.champ||n.type),nom=n=>tr(NOMS[ident(n)])||n.lib||tr('vide'),feuilles=n=>n.c?n.c.flatMap(feuilles):[n],arbre=()=>mod.arbres[P.a],en=(c,a=arbre())=>c.reduce((n,i)=>n.c[i],a),partout=(id,f)=>Object.values(mod.arbres).forEach(a=>feuilles(a).filter(n=>ident(n)===id).forEach(f)),chemin=id=>(cases.find(k=>ident(k.n)===id)||{}).ch,groupe=(a,id)=>{let r=null;const v=n=>{if(n.c){if(n.c.some(e=>!e.c&&ident(e)===id))r=n;n.c.forEach(v)}};v(a);return r};
/* Part d'une case ajoutée : la moyenne de ses voisines, sinon elle arrive écrasée */
const part=g=>{const v=g.c.filter(e=>!e.t&&Cartouche.visible(e));return v.length?v.reduce((s,e)=>s+(e.p||1),0)/v.length:1};
/* Toute case connue existe dans toutes les dispositions, masquée si besoin */
function completer(){const T=new Map;Object.values(mod.arbres).concat(Object.values(D.modeles.colonne.arbres)).forEach(a=>feuilles(a).forEach(n=>{if(!T.has(ident(n)))T.set(ident(n),n)}));for(const a of Object.values(mod.arbres)){const la=new Set(feuilles(a).map(ident));for(const[id,n]of T)if(!la.has(id)&&n.type!=='libre'){const m={...copie(n),cache:1};delete m.t;const g=groupe(a,'champ:echelle')||groupe(a,'champ:phase')||a;m.p=part(g);g.c.push(m)}}}
const photo=()=>({mod:copie(mod),val:{...val,...(val.logos && {logos:{...val.logos}}),...(val.indices && {indices:val.indices.map(r=>({...r}))})}}),remettre=e=>{mod=e.mod;val=e.val;cleP='';memoriser();tout()};
const annuler=()=>{if(avant.length){apres.push(photo());remettre(avant.pop())}},retablir=()=>{if(apres.length){avant.push(photo());remettre(apres.pop())}};
/* Fixe la taille de chaque enfant visible d'un groupe */
function tailles(n,L,T){const v=L.filter(q=>!q.e.t),sp=v.reduce((s,q)=>s+(q.e.p||1),0),st=v.reduce((s,q)=>s+T[L.indexOf(q)],0);if(v.length&&st>0)n.c.forEach(e=>{if(!e.t&&!Cartouche.visible(e))e.p=(e.p||1)*st/sp});L.forEach((q,i)=>q.e[q.e.t?'t':'p']=Math.max(.5,+T[i].toFixed(2)))}

function dessiner(){const[A,B]=Cartouche.FORMATS[fmt],[L,H]=ori?[B,A]:[A,B],vue=$('vue'),cv=$('cv'),W=vue.clientWidth-60,Q=vue.clientHeight-60;P=Cartouche.placer(mod,L,H);const l=P.l/P.k,h=P.h/P.k,min=Math.max(2.5,1.8/P.k),vals={...val,...apercuAuto(),format:fmt},opt={arbre:P.arbre,min,k:P.k,auto:AUTO};
 $('un').disabled=!avant.length;$('re').disabled=!apres.length;$('ong').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.u===mode));$('fo').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.f===fmt));$('or').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.o===ori));
 const vrai=Cartouche.svg(mod,vals,l,h,opt);$('trop').hidden=!vrai.trop.length;$('trop').textContent=tr('long').replace('{0}',fmt).replace('{1}',()=>vrai.trop.join(', '));
 const page=`<rect width="${L}" height="${H}" fill="#fff"/><rect x="10" y="10" width="${L-20}" height="${H-20}" fill="none" stroke="${mod.couleurs.trait}" stroke-width=".5"/><g transform="translate(${P.x} ${P.y}) scale(${P.k})">${vrai.html}</g>`;
 $('mini').innerHTML=`<svg viewBox="0 0 ${L} ${H}">${page}</svg>`;$('aide').textContent=mode==='f'?tr('aidePage'):tr('aide')+' '+tr('aideAuto');
 if(mode==='f'){K=Math.min(W/L,Q/H)*zoom;cv.innerHTML=`<svg style="cursor:pointer" width="${L*K}" height="${H*K}" viewBox="0 0 ${L} ${H}">${page}</svg>`;cv.firstChild.onclick=()=>vers('c');return}
 /* cartouche seul : la zone libre d'une colonne est raccourcie à l'écran */
 vL=l;vH=h;const R=[];Cartouche.disposer(P.arbre,0,0,l,h,[],R);const haut=R.find(g=>!g.ch.length),libre=haut&&!haut.H&&haut.L.find(q=>q.e.type==='libre'&&q.t>44);opt.F=libre?new Map(haut.L.map(q=>[q.e,[q===libre?44:q.t,q.t]])):null;if(libre)vH=h-libre.t+44;
 const kf=Math.min(W/vL,Q/vH);K=Math.min(4.2,Math.max(kf,Math.min(W/vL,1.9)))*zoom;const r=Cartouche.svg(mod,vals,vL,vH,opt);cases=r.cases;groupes=[];Cartouche.disposer(P.arbre,0,0,vL,vH,[],groupes,opt.F);
 cv.innerHTML=`<svg width="${vL*K}" height="${vH*K}" viewBox="0 0 ${vL} ${vH}">${r.html}</svg>`+cases.map((k,i)=>`<button class="k${ident(k.n)===sel?' on':''}" data-i="${i}" style="left:${k.x*K}px;top:${k.y*K}px;width:${k.l*K}px;height:${k.h*K}px" aria-label="${esc(nom(k.n))}">${k.n.type==='libre'?`<span>${tr('zone')}</span>`:''}</button>`).join('')
 +groupes.map((g,j)=>g.L.slice(1).map((q,i)=>{const[x,y,w,z]=q.b;return`<div class="bo ${g.H?'v':'h'}" data-g="${j}" data-n="${i}" style="left:${x*K}px;top:${y*K}px;${g.H?`height:${z*K}px`:`width:${w*K}px`}"></div>`}).join('')).join('')
 +(P.a==='colonne'||P.a==='angle'?`<div class="bo v" data-e="l" style="left:0;top:0;height:${vH*K}px"></div>`:'')+(P.a!=='colonne'?`<div class="bo h" data-e="h" style="left:0;top:0;width:${vL*K}px"></div>`:'')}
const vers=u=>{mode=u;zoom=1;fermer();dessiner()};
function fermer(){sel=null;const p=$('pop');if(p)p.remove()}
/* Petite fiche de la case, à côté d'elle */
const fonds=()=>[['','#fff',tr('sans')],['clair','clair',tr('clair')],['accent','accent',tr('fond')],['encre','encre',tr('fonce')]].filter(([v])=>v!=='encre'||mod.couleurs.encre!==mod.couleurs.accent||en(chemin(sel)).fond==='encre');
function fiche(garde){let p=$('pop');const k=mode==='c'&&cases.find(k=>ident(k.n)===sel);if(!k){fermer();return}if(garde&&p)return placerFiche(p,k);if(p)p.remove();p=document.createElement('div');p.id='pop';const n=k.n,id=sel,champ=n.type==='champ',lo=n.type==='logo',a=tr(AUTO[n.champ]),bt=(o,t,v,i)=>`<button class="b" data-o="${o}" ${v===undefined?'':`aria-pressed="${!!v}"`} aria-label="${i||t}" title="${i||t}">${t}</button>`;
 p.innerHTML=`<h2>${esc(nom(n))}<button class="x" data-o="fin">${tr('fermer')}</button></h2>${n.type==='libre'||n.type==='indices'?'':`<label>${tr('lib')}<input id="lib" maxlength="60" value="${esc(n.lib)}"></label>`}${a?`<p class="auto">${tr('auto')} ${a}</p>`:champ?`<label>${tr('contenu')}<textarea id="con" maxlength="500">${esc(val[n.champ])}</textarea></label>`:''}
 ${lo?`<div class="lo"><button class="b" data-o="logo">${(val.logos||{})[n.champ]?tr('changerLogo'):tr('choisirLogo')}</button>${(val.logos||{})[n.champ]?`<button class="b" data-o="sanslogo">${tr('retirerLogo')}</button>`:''}</div>${n.champ==='entreprise'?'':`<p class="auto">${tr('variable')}</p>`}`:''}
 ${champ?`<div class="o">${bt('gras',`<b>${tr('G')}</b>`,n.gras,tr('gras'))}${bt('moins','A−',undefined,tr('reduire'))}${bt('plus','A+',undefined,tr('agrandir'))}<i></i>${[['g',tr('gauche')],['c',tr('centre')],['d',tr('droite')]].map(([v,t])=>bt('al'+v,`<svg width="16" height="14" viewBox="0 0 16 14" stroke="currentColor" stroke-width="1.8"><path d="M0 2H16M${{g:0,c:3,d:6}[v]} 7H${{g:10,c:13,d:16}[v]}M0 12H16"/></svg>`,(n.al||'g')===v,tr('aligner')+' '+t.toLowerCase())).join('')}</div>`:''}${champ||lo?`<div class="o">${fonds().map(([v,c,t])=>`<button class="b c" data-o="fond${v}" style="--c:${mod.couleurs[c]||c}" aria-pressed="${(n.fond||'')===v}" aria-label="${t}" title="${t}"></button>`).join('')}</div>`:''}
 <div class="o">${bt('av','←',undefined,tr('avant'))}${bt('ap','→',undefined,tr('apres'))}<i></i><button class="b" data-o="retirer">${tr('retirerCase')}</button></div>`;$('vue').append(p);placerFiche(p,k);
 if($('lib'))$('lib').oninput=e=>acte(()=>partout(id,m=>m.lib=e.target.value),'lib'+id);if($('con'))$('con').oninput=e=>acte(()=>val[n.champ]=e.target.value,'con'+id);
 const deplacer=s=>{const c=chemin(id),g=en(c.slice(0,-1)),i=c.at(-1);let j=i+s;while(g.c[j]&&!Cartouche.visible(g.c[j]))j+=s;if(g.c[j])acte(()=>{const[m]=g.c.splice(i,1);g.c.splice(j,0,m)})};
 const F={fin(){fermer();dessiner()},logo(){cible=n.champ;$('fic').click()},sanslogo(){acte(()=>delete val.logos[n.champ])},gras(){const v=n.gras?0:1;acte(()=>partout(id,m=>m.gras=v))},moins(){acte(()=>en(chemin(id)).h=Math.max(2.5,+((n.h||3.5)*.88).toFixed(1)))},plus(){acte(()=>en(chemin(id)).h=Math.min(30,+((n.h||3.5)*1.14).toFixed(1)))},av(){deplacer(-1)},ap(){deplacer(1)},retirer(){retirer(id)}};
 p.onclick=e=>{const o=(e.target.closest('[data-o]')||{dataset:{}}).dataset.o;if(o===undefined)return;if(F[o])F[o]();else if(o.startsWith('fond'))acte(()=>partout(id,m=>{if(o.slice(4))m.fond=o.slice(4);else delete m.fond}));else acte(()=>partout(id,m=>m.al=o.slice(2)))}}
function placerFiche(p,k){const v=$('vue'),c=$('cv'),x=c.offsetLeft+k.x*K,y=c.offsetTop+k.y*K,w=k.l*K,h=k.h*K,W=p.offsetWidth,H=p.offsetHeight,G=v.scrollLeft,T=v.scrollTop,cw=v.clientWidth,ch=v.clientHeight,serre=(a,m,M)=>Math.max(m,Math.min(a,M));const cx=c.offsetLeft,cy=c.offsetTop,cr=cx+c.offsetWidth,cb=cy+c.offsetHeight;let l,t;
 /* de préférence hors du cartouche, sinon hors de la case */
 if(cr+10+W<G+cw){l=cr+10;t=y}else if(cx-10-W>G){l=cx-10-W;t=y}else if(cb+10+H<T+ch){l=x;t=cb+10}else if(cy-10-H>T){l=x;t=cy-10-H}else if(x+w+12+W<G+cw){l=x+w+12;t=y}else if(x-12-W>G){l=x-12-W;t=y}else{l=x;t=y+h+12+H<T+ch?y+h+12:y-12-H}
 p.style.left=serre(l,G+6,G+cw-W-6)+'px';p.style.top=serre(t,T+6,Math.max(T+6,T+ch-H-6))+'px'}
const retirer=id=>{fermer();acte(()=>partout(id,m=>m.cache=1))};
/* Cases à remettre ou à créer */
function puces(){const vues=new Set(feuilles(arbre()).filter(n=>!n.cache).map(ident)),M=feuilles(arbre()).filter(n=>n.cache&&!vues.has(ident(n)));$('puces').innerHTML=`<button class="b" data-id="">${tr('nouvelle')}</button>`+M.map(n=>`<button class="b" data-id="${esc(ident(n))}">${esc(n.type==='logo'&&n.champ!=='entreprise'?n.lib||'Logo':nom(n))}</button>`).join('')}
$('puces').onclick=e=>{const b=e.target.closest('[data-id]');if(!b)return;let id=b.dataset.id;if(mode!=='c')vers('c');const a=sel;if(id){sel=id;acte(()=>partout(id,m=>{delete m.cache}))}else{const c='case'+Date.now().toString(36);id='champ:'+c;sel=id;acte(()=>{val[c]='';Object.values(mod.arbres).forEach(t=>{const g=t===arbre()&&a&&groupe(t,a)||groupe(t,'champ:echelle')||t,L=g.c.filter(Cartouche.visible),m={type:'champ',champ:c,lib:tr('nouvelle')};if(L.length&&L.every(q=>q.t))m.t=Math.max(MINI,Math.min(...L.map(q=>q.t)));else m.p=part(g);g.c.splice(Math.max(0,a&&t===arbre()?g.c.findIndex(q=>!q.c&&ident(q)===a)+1:g.c.length),0,m)})});const i=$('lib');if(i){i.focus();i.select()}}montrerSel()};
function montrerSel(){const b=$('cv').querySelector('.k.on');if(b)b.scrollIntoView({block:'nearest',inline:'nearest'});fiche(true)}

/* Souris : cliquer choisit, tirer déplace, tirer un trait redimensionne */
const pt=e=>{const r=$('cv').getBoundingClientRect();return[(e.clientX-r.left)/K,(e.clientY-r.top)/K]};
$('cv').onpointerdown=e=>{if(mode!=='c'||e.button)return;const b=e.target.closest('.bo'),k=e.target.closest('.k');if(b){e.preventDefault();tire={b,d:pt(e),e0:b.dataset.e,g:groupes[b.dataset.g],n:+b.dataset.n,dim:[vL,vH],etat:photo(),K};b.classList.add('on');if($('pop'))$('pop').hidden=true}else if(k&&e.pointerType==='mouse')tire={k:cases[k.dataset.i],x:e.clientX,y:e.clientY}};
addEventListener('pointermove',e=>{if(!tire)return;const t=tire;if(t.b){const[x,y]=pt(e);let bouge=t.e0?null:t.g.H?x-t.d[0]:y-t.d[1];if(t.e0){const d=t.e0==='l'?(t.d[0]-x):(t.d[1]-y);t.b.style.transform=t.e0==='l'?`translateX(${-d*K}px)`:`translateY(${-d*K}px)`;t.v=d}else{const a=t.g.L[t.n].t,c=t.g.L[t.n+1].t,m=Math.min(MINI,a,c);t.v=Math.max(m-a,Math.min(c-m,bouge));t.b.style.transform=t.g.H?`translateX(${t.v*K}px)`:`translateY(${t.v*K}px)`}return}
 if(!t.f){if(Math.hypot(e.clientX-t.x,e.clientY-t.y)<6)return;t.f=document.createElement('div');t.f.id='fan';t.f.textContent=nom(t.k.n);document.body.append(t.f);t.i=document.createElement('div');t.i.id='ici';$('cv').append(t.i);$('cv').classList.add('glisse');if($('pop'))$('pop').hidden=true}
 t.f.style.left=e.clientX+14+'px';t.f.style.top=e.clientY+10+'px';const[x,y]=pt(e),c=cases.find(q=>x>=q.x&&x<=q.x+q.l&&y>=q.y&&y<=q.y+q.h);t.vers=null;t.i.hidden=true;if(!c||c===t.k)return;const s=[['g',x-c.x],['d',c.x+c.l-x],['h',(y-c.y)*1.3],['b',(c.y+c.h-y)*1.3]].sort((a,b)=>a[1]-b[1])[0][0];t.vers=[ident(c.n),s];t.i.hidden=false;const z=5;Object.assign(t.i.style,s==='g'||s==='d'?{left:(s==='g'?c.x:c.x+c.l)*K-z/2+'px',top:c.y*K+'px',width:z+'px',height:c.h*K+'px'}:{left:c.x*K+'px',top:(s==='h'?c.y:c.y+c.h)*K-z/2+'px',width:c.l*K+'px',height:z+'px'})});
function poserCase(id,vid,cote){const a=arbre(),c=chemin(id),g=en(c.slice(0,-1)),n=en(c),H=cote==='g'||cote==='d',apr=cote==='d'||cote==='b';g.c.splice(c.at(-1),1);delete n.t;delete n.p;const net=q=>{if(q.c)q.c=q.c.filter(e=>{net(e);return!e.c||e.c.length})};net(a);
 const v=groupe(a,vid),i=v.c.findIndex(e=>!e.c&&ident(e)===vid),t=v.c[i];if(v.d===(H?'h':'v')){if(t.t){n.t=t.t=Math.max(MINI,t.t/2)}else n.p=t.p=(t.p||1)/2;v.c.splice(i+(apr?1:0),0,n)}else{const q={d:H?'h':'v',c:apr?[t,n]:[n,t]};if(t.t){q.t=t.t;delete t.t}else if(t.p){q.p=t.p;delete t.p}v.c[i]=q}}
addEventListener('pointerup',e=>{const t=tire;tire=null;if(!t)return;if(t.b){t.b.classList.remove('on');if(!t.v||Math.abs(t.v)*K<1){dessiner();fiche();return}acte(()=>{if(t.e0){const d=[...((mod.dims||{})[P.a]||Cartouche.DIMS[P.a])],i=t.e0==='l'?0:1;d[i]=Math.round(Math.max(i?30:70,Math.min(i?200:320,d[i]+t.v)));(mod.dims??={})[P.a]=d}else{const T=t.g.L.map(q=>q.r);T[t.n]+=t.v;T[t.n+1]-=t.v;tailles(t.g.n,t.g.L,T)}});return}
 if(!t.f){sel=ident(t.k.n);dessiner();fiche();return}t.f.remove();$('cv').classList.remove('glisse');if(t.vers){sel=ident(t.k.n);acte(()=>poserCase(sel,...t.vers))}else{dessiner();fiche()}});
addEventListener('pointercancel',()=>{if(tire){if(tire.f)tire.f.remove();tire=null;$('cv').classList.remove('glisse');dessiner()}});
$('cv').onclick=e=>{const k=e.target.closest('.k');if(k&&(e.detail===0||e.pointerType!=='mouse')){sel=ident(cases[k.dataset.i].n);dessiner();fiche()}};
$('vue').addEventListener('pointerdown',e=>{if(e.target===$('vue')&&sel){fermer();dessiner()}});
addEventListener('keydown',e=>{const s=/INPUT|TEXTAREA|SELECT/.test(e.target.tagName);if((e.ctrlKey||e.metaKey)&&/^[zy]$/i.test(e.key)&&!(s&&e.target.type!=='color'&&!avant.length)){e.preventDefault();if(e.key.toLowerCase()==='y'||e.shiftKey)retablir();else annuler()}else if(!s&&sel&&(e.key==='Delete'||e.key==='Backspace')){e.preventDefault();retirer(sel)}else if(e.key==='Escape'&&sel){fermer();dessiner()}});

/* Panneau */
function tout(garde){interfaceLangue();dessiner();fiche(garde);puces();const L=(val.logos||{}).entreprise,met=(e,v)=>{if(document.activeElement!==e)e.value=v??''};$('monlogo').innerHTML=`${L?`<img src="${esc(L)}" alt="${tr('logo')}">`:''}<button class="b" id="ml">${L?tr('changer'):tr('choisir')}</button>${L?`<button class="b" id="mr">${tr('retirer')}</button>`:`<span class="n">${tr('images')}</span>`}`;$('ml').onclick=()=>{cible='entreprise';$('fic').click()};if(L)$('mr').onclick=()=>acte(()=>delete val.logos.entreprise);
 met($('ent'),val.entreprise);met($('coo'),val.coordonnees);$('mod').innerHTML=Object.keys(D.modeles).map(k=>{const z=Cartouche.placer({...mod,ancrage:k,dims:{}},841,594);return`<button data-k="${k}" aria-pressed="${k===mod.ancrage}"><svg viewBox="0 0 841 594"><rect x="6" y="6" width="829" height="582" fill="#fff" stroke="#8794a3" stroke-width="8"/><rect x="${z.x}" y="${z.y}" width="${z.l}" height="${z.h}" fill="${mod.couleurs.accent}"/></svg>${tr(k)}</button>`}).join('');
 met($('accent'),mod.couleurs.accent);met($('encre'),mod.couleurs.encre);$('police').value=mod.police}
$('mod').onclick=e=>{const b=e.target.closest('[data-k]');if(b&&b.dataset.k!==mod.ancrage){fermer();acte(()=>mod.ancrage=b.dataset.k)}};$('raz').onclick=()=>{fermer();acte(()=>{const a=P.a,perso=feuilles(arbre()).filter(n=>/^case/.test(n.champ||'')&&!n.cache),t=copie(D.modeles.colonne.arbres[a]);traduireArbre(t,'fr',mod.langue);perso.forEach(n=>{const m=copie(n);delete m.t;delete m.p;groupe(t,'champ:echelle').c.push(m)});mod.arbres[a]=t;if(mod.dims)delete mod.dims[a];completer()})};
$('ent').oninput=e=>acte(()=>val.entreprise=e.target.value,'ent');$('coo').oninput=e=>acte(()=>val.coordonnees=e.target.value,'coo');$('accent').oninput=e=>acte(()=>mod.couleurs.accent=e.target.value,'accent');$('encre').oninput=e=>acte(()=>mod.couleurs.encre=mod.couleurs.trait=e.target.value,'encre');$('police').onchange=e=>acte(()=>mod.police=e.target.value);
$('fo').innerHTML=Object.keys(Cartouche.FORMATS).map(f=>`<button data-f="${f}">${f}</button>`).join('');const regle=()=>{zoom=1;dessiner();fiche();puces()};$('fo').onclick=e=>{if(e.target.dataset.f){fmt=e.target.dataset.f;regle()}};$('or').onclick=e=>{if(e.target.closest("[data-o]")){ori=e.target.closest("[data-o]").dataset.o;regle()}};$('ong').onclick=e=>{const b=e.target.closest("[data-u]");if(b)vers(b.dataset.u)};
$('zm').onclick=()=>{zoom=Math.max(.4,zoom/1.25);dessiner();fiche(true)};$('zp').onclick=()=>{zoom=Math.min(5,zoom*1.25);dessiner();fiche(true)};$('za').onclick=()=>{zoom=1;dessiner();fiche(true)};$('un').onclick=annuler;$('re').onclick=retablir;
$('mini').onclick=()=>vers(mode==='f'?'c':'f');
async function poserLogo(f,k){$('el').textContent='';try{const u=await Cartouche.logo(f);if(!logoValide(u))throw Error(tr('illisible'));acte(()=>(val.logos??={})[k]=u)}catch(e){$('el').textContent=e.message;$('el').scrollIntoView({block:'nearest'})}}
$('fic').onchange=()=>{const f=$('fic').files[0];if(f)poserLogo(f,cible);$('fic').value=''};


// Toutes les entrées externes (injection, fichier et brouillon) passent ici.
const objet=x=>x!==null && typeof x==='object' && !Array.isArray(x);
const texte=(x,n)=>typeof x==='string' && x.length<=n;
const champ=x=>typeof x==='string' && /^\w{1,40}$/.test(x) && !(x in Object.prototype);
const taille=(x,min=0)=>typeof x==='number' && x>=min && x<=1200;
const exiger=ok=>{if(!ok) throw Error(tr('invalide'))};
function verifierCase(n,p=0) {
  exiger(objet(n) && p<=12);
  for (const k of ['t','p','h']) if(k in n) exiger(taille(n[k],.01));
  if ('c' in n) {
    exiger(['v','h'].includes(n.d) && Array.isArray(n.c) && n.c.length && n.c.length<=40);
    return n.c.reduce((s,e)=>s+verifierCase(e,p+1),0);
  }
  exiger(['champ','logo','indices','libre'].includes(n.type));
  if (['champ','logo'].includes(n.type) || 'champ' in n) exiger(champ(n.champ));
  if (n.type==='champ') exiger(!['logos','noms','indices'].includes(n.champ));
  exiger(['','clair','accent','encre'].includes(n.fond??'') && (!('al' in n)||['g','c','d'].includes(n.al)));
  for(const k of ['lib','txt']) if(k in n) exiger(texte(n[k],600));
  for(const k of ['cache','gras']) if(k in n) exiger([0,1,true,false].includes(n[k]));
  if ('colonnes' in n) exiger(Array.isArray(n.colonnes) && n.colonnes.length===4 && n.colonnes.every(x=>taille(x)));
  return 1;
}
const styles={cote:['oblique','fleche','point'],traits:['fin','normal','fort'],murs:['plein','hachure','gris'],texte:['2.5','3','3.5',2.5,3,3.5],rendu:['couleur','noir']};
function logoValide(x) {
  if(!texte(x,2100000) || !/^data:image\/(svg\+xml|png|jpeg);base64,[A-Za-z0-9+/]+={0,2}$/.test(x)) return false;
  const octets=atob(x.split(',')[1]);
  if(x.startsWith('data:image/png')) return octets.startsWith('\x89PNG\r\n\x1a\n');
  if(x.startsWith('data:image/jpeg')) return octets.startsWith('\xff\xd8\xff');
  // Les SVG sont toujours rendus comme images, sans insérer leurs balises.
  if(/<!DOCTYPE|<!ENTITY|<\?xml-stylesheet/i.test(octets)) return false;
  const doc=new DOMParser().parseFromString(octets,'image/svg+xml');
  if(doc.documentElement.localName!=='svg'||doc.querySelector('parsererror')) return false;
  for(const e of doc.querySelectorAll('*')) {
    if(/^(script|foreignObject|animate.*|set|iframe|object|embed|a)$/i.test(e.localName)) return false;
    for(const a of e.attributes) {
      if(/^on/i.test(a.localName)||(/^(href|src)$/i.test(a.localName)&&!a.value.startsWith('#'))) return false;
    }
  }
  return true;
}
function verifier(j,images=true) {
  exiger(objet(j) && j.version===1 && objet(j.modele) && objet(j.valeurs));
  const {modele:m,valeurs:v}=j;
  exiger(['colonne','angle','bande'].includes(m.ancrage) && Object.hasOwn(langues,m.langue));
  exiger(['Arial','Verdana','Georgia','Century Gothic'].includes(m.police));
  exiger(objet(m.couleurs) && Object.keys(m.couleurs).length===5);
  for(const k of ['encre','accent','second','clair','trait']) exiger(texte(m.couleurs[k],7) && /^#[\da-f]{6}$/i.test(m.couleurs[k]));
  exiger(objet(m.arbres) && Object.keys(m.arbres).length===4);
  for(const k of Object.keys(Cartouche.DIMS)) {
    const a=m.arbres[k];
    exiger(a?.c && verifierCase(a)<=120);
    const ids=feuilles(a).map(ident);
    exiger(new Set(ids).size===ids.length);
  }
  if('mots' in m) {
    exiger(objet(m.mots));
    for(const [k,x] of Object.entries(m.mots)) {
      const n={prov:2,logo:2,ind:4,vues:0,allonge:0}[k];
      exiger(n!==undefined && (n ? Array.isArray(x) && x.length===n && x.every(y=>texte(y,60)) : texte(x,60)));
    }
  }
  for(const k of ['style','dims']) if(k in m) exiger(objet(m[k]));
  for(const [k,x] of Object.entries(m.style||{})) exiger(Object.hasOwn(styles,k) && styles[k].includes(x));
  for(const [k,d] of Object.entries(m.dims||{})) exiger(Object.hasOwn(Cartouche.DIMS,k) && Array.isArray(d) && d.length===2 && d.every(x=>taille(x)));
  for(const [k,x] of Object.entries(v)) {
    exiger(champ(k));
    if(k==='indices') exiger(Array.isArray(x) && x.length<=60 && x.every(r=>objet(r)&&Object.values(r).every(z=>texte(z,200))));
    else if(k==='logos'||k==='noms') {
      exiger(objet(x) && Object.keys(x).length<=12);
      for(const [nom,y] of Object.entries(x)) exiger(champ(nom) && (k==='logos'?(!images||logoValide(y)):texte(y,200)));
    } else exiger(texte(x,600));
  }
}
function lire(source) {
  const j=JSON.parse(source, (k,v)=>{
    if(k==='__proto__'||k==='constructor'||k==='prototype') throw Error();
    return v;
  });
  if(!Object.hasOwn(j.modele,'langue')) j.modele.langue='fr';
  verifier(j);
  return j;
}
const cleLocale='tireligne.cartouche.v2';
const fichier=()=>({version:1,modele:mod,valeurs:val});
const message=cle=>$('etat').textContent=tr(cle)||'';
function memoriser(etat="modifie") {
  try {
    localStorage.setItem(cleLocale,JSON.stringify(fichier()));
    message(etat);
  } catch { message('stockage') }
}
function acte(f,cle='') {
  const t=Date.now(), precedent=photo();
  f();
  try { verifier(fichier(),false) }
  catch {
    mod=precedent.mod; val=precedent.val;
    fermer(); tout(); message('limite'); return;
  }
  if(!cle||cle!==cleP||t-tP>900) {
    avant.push(precedent);
    if(avant.length>80) avant.shift();
  }
  apres=[]; cleP=cle; tP=t;
  memoriser(); tout(!!cle);
}
function charger(j,etat) {
  fermer(); avant=[]; apres=[]; cleP=''; mode='c'; zoom=1;
  mod=j.modele; val=j.valeurs; delete mod.style;
  $('el').textContent=''; $('reprendre').hidden=true;
  tout(); message(etat);
}
$('langue').onchange=e=>acte(()=>changerLangue(e.target.value));
addEventListener('dragover',e=>e.preventDefault());
addEventListener('drop',e=>{e.preventDefault();const f=e.dataTransfer.files[0];if(f)poserLogo(f,'entreprise')});
$('ok').onclick=()=>{
  const j=fichier();
  try { verifier(j) } catch { message('limite'); return }
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([JSON.stringify(j,null,2)],{type:'application/json'}));
  a.download='tireligne-cartouche.json';
  a.click(); setTimeout(()=>URL.revokeObjectURL(a.href),60000);
  message('sauve'); fermer(); dessiner(); $('fini').showModal();
};
addEventListener('resize',()=>{dessiner();fiche(true)});
function demarrer() {
  const defaut={version:1,modele:copie(modeles.colonne),valeurs:copie(valeursInitiales)};
  defaut.modele.langue='fr';
  delete defaut.modele.arbre;
  let brouillon, injecte, erreur;
  try {
    const brut=localStorage.getItem(cleLocale);
    if(brut) brouillon=lire(brut);
  } catch { erreur='stockage' }
  const source=$('donnees').textContent.trim();
  if(source!=='null') {
    try { injecte=lire(source) } catch { erreur='invalide' }
  }
  charger(injecte||brouillon||defaut,erreur||(!injecte&&brouillon?'brouillon':''));
  // Première ouverture : langue donnée par l'IA, sinon celle du navigateur.
  if(!injecte && !brouillon) {
    const l=document.documentElement.dataset.langue||(navigator.language.slice(0,2) in langues?navigator.language.slice(0,2):'en');
    if(l!==mod.langue) { changerLangue(l); tout(); }
  }
  if(injecte && brouillon && JSON.stringify(injecte)!==JSON.stringify(brouillon)) {
    $('reprendre').hidden=false;
    $('reprendre').onclick=()=>charger(brouillon,'brouillon');
  }
}
demarrer();
