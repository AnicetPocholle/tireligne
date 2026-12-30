'use strict';
// Traductions : langues.json, insérées par construire.py et partagées avec cartouche.py.
/*LANGUES*/
const valeursInitiales = {entreprise:'Votre entreprise', coordonnees:'Adresse\nTéléphone, courriel'};
// Montré en clair dans les cases remplies à chaque plan. Jamais enregistré.
const apercuAuto = () => ({
  affaire:tr('xAffaire'), adresse:tr('xAdresse'), titre:tr('xTitre'), phase:tr('xPhase'), niveau:tr('xNiveau'),
  noaffaire:'0000', echelle:'1/50', date:tr('xDate'), numero:'001', indice:'A', indices:[]
});

function tr(cle, langue=mod?.langue) {
  return textes[cle]?.[langue in langues?langue:'en'];
}

function interfaceLangue() {
  if(!$('langue').options.length) $('langue').innerHTML=Object.entries(langues).map(([k,n])=>`<option value="${k}">${n}</option>`).join('');
  document.documentElement.lang = $('langue').value = mod.langue;
  document.querySelectorAll('[data-tr]').forEach(e=>e.textContent=tr(e.dataset.tr));
  document.querySelectorAll('[data-aria]').forEach(e=>e.setAttribute('aria-label',tr(e.dataset.aria)));
}

// Ne traduire que les libellés de série, jamais le contenu ajouté par la personne.
const libelles = {
  client:'client', partenaire:'partenaire', affaire:'affaire', adresse:'adresse',
  titre:'plan', phase:'phase', echelle:'ech', format:'format', lot:'lot',
  niveau:'niveau', noaffaire:'noaffaire', dessine:'dessine', verifie:'verifie',
  date:'jour', numero:'num', indice:'revision'
};
function traduireArbre(arbre, de, vers) {
  for (const n of feuilles(arbre)) {
    const cle=n.champ==='indice' && n.lib===tr('ind',de) ? 'ind' : libelles[n.champ];
    if (cle && n.lib===tr(cle,de)) n.lib=tr(cle,vers);
  }
}
function changerLangue(langue) {
  const de=mod.langue;
  for (const a of Object.values(mod.arbres)) traduireArbre(a,de,langue);
  for (const [k,cle] of Object.entries({entreprise:'entreprise',coordonnees:'contact'})) {
    if (val[k]===tr(cle,de)) val[k]=tr(cle,langue);
  }
  delete mod.mots;
  mod.langue=langue;
}

