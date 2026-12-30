# Tireligne: floor plans and technical drawings with AI

English · [Français](README.fr.md)

**Describe your drawing. Your AI draws it, with your own title block.**

Tireligne is a free skill for Claude Code, Codex and Antigravity. It teaches them to produce real technical drawings: a DXF you can edit in your CAD software, and a PDF to scale.

> I'm an apprentice engineer. I was spending too much time on my drawings, so I made the tool I was missing. It's yours.

## What you can ask

- "Draw me an 8 m by 5 m workshop with two windows and a door."
- "Here is the architect's plan. Add my sockets and lights to it."
- "On this drawing, move the door 40 cm. Leave the rest alone."
- "I want to create my title block."

Speak your own language: it answers and draws in the same one. The title block page comes in English, French, German, Italian, Spanish, Portuguese, Dutch, Polish and Romanian.

## Examples

Each drawing came from the single message quoted above it, with Claude Opus 5.6. The companies are invented. The files are given as they came out, and none has been checked by a professional.

### A single-storey house, in French

> Je veux construire une petite maison de plain-pied d'environ 90 m² : séjour avec cuisine ouverte plein sud, 3 chambres, salle de bain, WC séparé, cellier et une terrasse. Fais-moi le plan meublé, la façade sud et une coupe.

[![A single-storey house, in French](examples/house.png)](examples/house.pdf)

[![A single-storey house, in French, 2](examples/house-2.png)](examples/house.pdf)

Two sheets: furnished plan with areas, south elevation and section. [PDF](examples/house.pdf) · [DXF](examples/house.dxf)

### A 30-seat café, in Spanish

> Quiero montar una cafetería en un local de 12 x 7 m, con barra, cocina pequeña, aseo accesible y unas 30 plazas. Hazme la planta con el mobiliario y una sección.

[![A 30-seat café, in Spanish](examples/cafe.png)](examples/cafe.pdf)

Furnished plan, section, equipment list. [PDF](examples/cafe.pdf) · [DXF](examples/cafe.dxf)

### A garden office, in English

> A small timber garden office, 4 m by 3 m, one door, two windows, flat roof. Plan, front elevation and a section please.

[![A garden office, in English](examples/garden-office.png)](examples/garden-office.pdf)

Plan, elevation, section, two details and the base. [PDF](examples/garden-office.pdf) · [DXF](examples/garden-office.dxf)

### A steel platform, in German

> Ich brauche eine Werkstattzeichnung für eine kleine Wartungsbühne aus Stahl: 2 m lang, 1 m breit, Standfläche auf 1,20 m Höhe, mit Treppe und Geländer. Mit Stückliste.

[![A steel platform, in German](examples/steel-platform.png)](examples/steel-platform.pdf)

Three views, details, drilled parts and a parts list with weights. [PDF](examples/steel-platform.pdf) · [DXF](examples/steel-platform.dxf)

### A bathroom, in Italian

> Devo rifare un bagno di 2,40 x 1,80 m: doccia walk-in, lavabo, wc sospeso, termoarredo. Mi serve la pianta e i prospetti delle pareti con le piastrelle.

[![A bathroom, in Italian](examples/bathroom.png)](examples/bathroom.pdf)

Plan, floor tiling and four tiled walls. A second message asked it to move five dimensions that were cut off at the edge. [PDF](examples/bathroom.pdf) · [DXF](examples/bathroom.dxf)

Your results will vary with the AI you use and the details you give.

## Install

You need Claude Code, Codex or Antigravity, and [Python](https://www.python.org/downloads/) 3.10 or later. The drawing tools install themselves on first use, in a separate folder.

**In Claude Code:** `/plugin marketplace add AnicetPocholle/tireligne`, then `/plugin install tireligne@tireligne`.

**With Node.js, for most AI tools:** `npx skills add AnicetPocholle/tireligne`.

**Anywhere, the easy way:** give your AI the address of this page and say "install this skill".

**By hand:** copy the `skills/tireligne` folder to the right place.

| Tool | For all your projects | For one project |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex | `~/.agents/skills/` | `.agents/skills/` |
| Antigravity | see its documentation | `.agents/skills/` |

## Get started

Say **"Start Tireligne"**. Your AI guides you:

1. **Your title block.** Already have one? Send a photo, a PDF or an old drawing and it rebuilds it. If not, a page opens: add your logo, move the cells, pick your colours, then click **Save**.
2. **Your first drawing.** Describe it as you would to a colleague, or drop in a drawing to modify.

Your title block goes on every drawing. Scale and sheet size fill themselves in. The page works offline and sends nothing.

## Good to know

- **Have every drawing checked by a qualified professional before building from it.** AI makes mistakes. Tireligne draws: it does not design structures and does not guarantee compliance with any standard.
- Your files are read by the AI you use. Make sure you are allowed to share them with it.
- Tested on Windows with Claude Code and Codex. Mac, Linux and Antigravity should work but have not been tested yet: tell us how it goes.
- Metric units and A0 to A4 sheets. Feet and inches and US sheet sizes are not supported yet.
- Tireligne reads and writes DXF. Save a DWG as DXF first.
- Your title block stays on your computer, in the `.tireligne` folder of your home directory.

## Feedback

Something went wrong, or a drawing came out great? [Open an issue](https://github.com/AnicetPocholle/tireligne/issues), in any language. If Tireligne helped you, a star helps others find it.

## Licence

Free and open source, under the MIT licence. The Archivo font in the editor is under the OFL licence. Drawing relies on [ezdxf](https://github.com/mozman/ezdxf).
