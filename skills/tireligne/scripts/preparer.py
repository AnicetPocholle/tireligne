"""Tireligne : prépare Python une fois pour toutes. La dernière ligne donne l'interpréteur à utiliser pour tous les autres scripts.
Rien n'est installé dans le système : tout va dans « .tireligne/venv », dans le dossier personnel."""
import os,subprocess,sys,venv
ICI=os.path.dirname(os.path.abspath(__file__));V=os.path.join(os.path.expanduser('~'),'.tireligne','venv');P=os.path.join(V,'Scripts','python.exe') if os.name=='nt' else os.path.join(V,'bin','python')
TEST='import ezdxf,numpy,matplotlib,PIL,fontTools;assert tuple(map(int,ezdxf.__version__.split(".")[:2]))>=(1,3)'
def pret(p):
    try: return subprocess.run([p,'-c',TEST],capture_output=True).returncode==0
    except OSError: return False
if __name__=='__main__':
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception: pass
    if sys.version_info<(3,10): raise SystemExit('Python 3.10 ou plus récent est nécessaire : https://www.python.org/downloads/')
    if not pret(P):
        if pret(sys.executable): P=sys.executable
        else:
            print('Première utilisation : installation des outils de dessin (une à deux minutes)...',flush=True);venv.create(V,with_pip=True,clear=os.path.exists(V))
            r=subprocess.run([P,'-m','pip','install','--quiet','--disable-pip-version-check','-r',os.path.join(ICI,'requirements.txt')])
            if r.returncode or not pret(P): raise SystemExit('Installation impossible. Vérifier la connexion Internet, ou autoriser le réseau, puis relancer.')
    print('Prêt. Utiliser cet interpréteur :');print(P)
