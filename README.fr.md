# Tireligne : vos plans et dessins techniques avec l’IA

[English](README.md) · Français

**Décrivez votre plan, votre IA le dessine, avec votre cartouche.**

Tireligne est une compétence gratuite pour Claude Code, Codex et Antigravity. Elle leur apprend à sortir de vrais plans : un DXF modifiable dans votre logiciel de dessin et un PDF à l'échelle.

> Je suis apprenti ingénieur. Je passais trop de temps sur mes plans, alors j'ai créé l'outil qui me manquait. Je vous le donne.

## Ce que vous pouvez demander

- « Dessine-moi un local de 8 m par 5, avec deux fenêtres et une porte. »
- « Voici le plan de l'architecte. Ajoute mes prises et mes luminaires dessus. »
- « Sur ce plan, décale la porte de 40 cm. Le reste ne bouge pas. »
- « Je veux créer mon cartouche. »

## Exemples

Chaque plan vient du seul message cité au-dessus, avec Claude Opus 5.6. Les entreprises sont inventées. Les fichiers sont donnés tels quels, et aucun n’a été vérifié par un professionnel.

### Une maison de plain-pied, en français

> Je veux construire une petite maison de plain-pied d'environ 90 m² : séjour avec cuisine ouverte plein sud, 3 chambres, salle de bain, WC séparé, cellier et une terrasse. Fais-moi le plan meublé, la façade sud et une coupe.

[![Une maison de plain-pied, en français](examples/house.png)](examples/house.pdf)

[![Une maison de plain-pied, en français, 2](examples/house-2.png)](examples/house.pdf)

Deux feuilles : plan meublé avec les surfaces, façade sud et coupe. [PDF](examples/house.pdf) · [DXF](examples/house.dxf)

### Un café de 30 places, en espagnol

> Quiero montar una cafetería en un local de 12 x 7 m, con barra, cocina pequeña, aseo accesible y unas 30 plazas. Hazme la planta con el mobiliario y una sección.

[![Un café de 30 places, en espagnol](examples/cafe.png)](examples/cafe.pdf)

Plan meublé, coupe et liste des équipements. [PDF](examples/cafe.pdf) · [DXF](examples/cafe.dxf)

### Un bureau de jardin, en anglais

> A small timber garden office, 4 m by 3 m, one door, two windows, flat roof. Plan, front elevation and a section please.

[![Un bureau de jardin, en anglais](examples/garden-office.png)](examples/garden-office.pdf)

Plan, façade, coupe, deux détails et les appuis. [PDF](examples/garden-office.pdf) · [DXF](examples/garden-office.dxf)

### Une plateforme métallique, en allemand

> Ich brauche eine Werkstattzeichnung für eine kleine Wartungsbühne aus Stahl: 2 m lang, 1 m breit, Standfläche auf 1,20 m Höhe, mit Treppe und Geländer. Mit Stückliste.

[![Une plateforme métallique, en allemand](examples/steel-platform.png)](examples/steel-platform.pdf)

Trois vues, détails, pièces percées et nomenclature avec les masses. [PDF](examples/steel-platform.pdf) · [DXF](examples/steel-platform.dxf)

### Une salle de bain, en italien

> Devo rifare un bagno di 2,40 x 1,80 m: doccia walk-in, lavabo, wc sospeso, termoarredo. Mi serve la pianta e i prospetti delle pareti con le piastrelle.

[![Une salle de bain, en italien](examples/bathroom.png)](examples/bathroom.pdf)

Plan, calepinage du sol et quatre murs carrelés. Un second message a demandé de déplacer cinq cotes coupées par le bord. [PDF](examples/bathroom.pdf) · [DXF](examples/bathroom.dxf)

Le résultat dépend de l’IA que vous utilisez et des précisions que vous donnez.

## Installer

Il vous faut Claude Code, Codex ou Antigravity, et [Python](https://www.python.org/downloads/) 3.10 ou plus récent. Les outils de dessin s'installent seuls à la première utilisation, dans un dossier à part.

**Dans Claude Code :** `/plugin marketplace add AnicetPocholle/tireligne`, puis `/plugin install tireligne@tireligne`.

**Avec Node.js, pour la plupart des outils :** `npx skills add AnicetPocholle/tireligne`.

**Partout, le plus simple :** donnez l'adresse de cette page à votre IA et dites-lui « installe cette compétence ».

**À la main :** copiez le dossier `skills/tireligne` au bon endroit.

| Outil | Pour tous vos projets | Pour un seul projet |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex | `~/.agents/skills/` | `.agents/skills/` |
| Antigravity | voir sa documentation | `.agents/skills/` |

## Démarrer

Dites **« Démarre Tireligne »**. Votre IA vous guide :

1. **Votre cartouche.** Vous en avez déjà un ? Envoyez une photo, un PDF ou un ancien plan, elle le refait. Sinon, une page s'ouvre : vous ajoutez votre logo, déplacez les cases, choisissez vos couleurs, puis cliquez sur **Enregistrer**.
2. **Votre premier plan.** Décrivez-le comme à un collègue, ou déposez un plan à modifier.

Le cartouche sera posé sur tous vos plans. L'échelle et le format se remplissent seuls. La page fonctionne sans Internet et n'envoie rien.

## À savoir

- **Votre langue :** parlez-lui dans la vôtre, il répond et dessine dans la même. La page du cartouche existe en français, anglais, allemand, italien, espagnol, portugais, néerlandais, polonais et roumain.
- **Faites vérifier chaque plan par un professionnel avant de l'exécuter.** L'IA peut se tromper. Tireligne dessine : il ne calcule pas une structure et ne garantit aucune conformité.
- Vos fichiers sont lus par l'IA que vous utilisez. Vérifiez que vous avez le droit de les lui confier.
- Essayé sous Windows avec Claude Code et Codex. Mac, Linux et Antigravity devraient fonctionner, mais n’ont pas encore été essayés : dites-nous ce qu’il en est.
- Unités métriques et feuilles A0 à A4. Pieds, pouces et formats américains ne sont pas encore gérés.
- Tireligne lit et écrit le DXF. Pour un DWG, enregistrez-le d'abord en DXF.
- Votre cartouche est rangé sur votre ordinateur, dans le dossier `.tireligne` de votre dossier personnel.

## Votre avis

Un problème, ou un plan réussi ? [Écrivez-le ici](https://github.com/AnicetPocholle/tireligne/issues), dans votre langue. Si Tireligne vous a aidé, une étoile aide les autres à le trouver.

## Licence

Gratuit et libre, sous licence MIT. La police Archivo de l'éditeur est sous licence OFL. Le dessin s'appuie sur [ezdxf](https://github.com/mozman/ezdxf).
