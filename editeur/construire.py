"""Assemble l'éditeur autonome, sans dépendance ni accès réseau."""
import base64
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
ASSETS = ICI.parent / "skills" / "tireligne" / "assets"


def construire():
    modeles = {
        nom: json.loads((ASSETS / "modeles" / (nom + ".json")).read_text("utf-8"))
        for nom in ("colonne", "angle", "bande")
    }
    police = base64.b64encode((ICI / "archivo.woff2").read_bytes()).decode("ascii")
    html = (ICI / "cartouche.html").read_text("utf-8")
    html = html.replace("/archivo.woff2", "data:font/woff2;base64," + police)
    donnees = json.dumps(modeles, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    html = html.replace("/*MODELES*/", "const modeles = " + donnees + ";")
    langues = json.loads((ICI / "langues.json").read_text("utf-8"))
    codes = set(langues["langues"])
    for cle, x in langues["textes"].items():
        assert set(x) == codes and all(x.values()), "traduction incomplète : " + cle
    (ASSETS / "langues.json").write_bytes((ICI / "langues.json").read_bytes())
    for fichier in ("langues.js", "cartouche.js", "editeur.js"):
        js = (ICI / fichier).read_text("utf-8")
        for cle in ("langues", "textes"):
            js = js.replace("/*LANGUES*/", "const " + cle + " = " + json.dumps(langues[cle], ensure_ascii=False).replace("<", r"\u003c") + ";\n/*LANGUES*/")
        js = js.replace("/*LANGUES*/", "")
        html = html.replace(f'<script src="{fichier}"></script>', f"<script>\n{js}\n</script>")
    assert html.count('<script id="donnees" type="application/json">null</script>') == 1
    (ASSETS / "editeur.html").write_bytes(html.encode("utf-8"))


if __name__ == "__main__":
    construire()
