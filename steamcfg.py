# -*- coding: utf-8 -*-
"""Le e grava as Opcoes de inicializacao (LaunchOptions) da Steam no Linux/Steam Deck.
A Steam precisa estar fechada: ela regrava localconfig.vdf ao sair."""
import glob, os, shutil, subprocess, time

def _tok(s):
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c in " \t\r\n": i += 1; continue
        if c == "/" and s[i:i+2] == "//":
            while i < n and s[i] != "\n": i += 1
            continue
        if c in "{}": yield c; i += 1; continue
        if c == '"':
            j, buf = i + 1, []
            while j < n and s[j] != '"':
                if s[j] == "\\" and j + 1 < n: buf.append(s[j:j+2]); j += 2
                else: buf.append(s[j]); j += 1
            yield ("s", "".join(buf)); i = j + 1; continue
        j = i
        while j < n and s[j] not in " \t\r\n{}\"": j += 1
        yield ("s", s[i:j]); i = j

def carregar(texto):
    toks = list(_tok(texto)); pos = 0
    def bloco():
        nonlocal pos
        itens = []
        while pos < len(toks):
            t = toks[pos]
            if t == "}": pos += 1; return itens
            k = t[1]; pos += 1
            v = toks[pos]
            if v == "{": pos += 1; itens.append([k, bloco()])
            else: itens.append([k, v[1]]); pos += 1
        return itens
    return bloco()

def salvar(itens, nivel=0):
    out, tab = [], "\t" * nivel
    for k, v in itens:
        if isinstance(v, list):
            out.append(f'{tab}"{k}"\n{tab}{{\n{salvar(v, nivel + 1)}{tab}}}\n')
        else:
            out.append(f'{tab}"{k}"\t\t"{v}"\n')
    return "".join(out)

def _filho(itens, nome, criar=True):
    for it in itens:
        if it[0].lower() == nome.lower() and isinstance(it[1], list): return it[1]
    if not criar: return None
    novo = []; itens.append([nome, novo]); return novo

def _app(arvore, appid, criar=True):
    no = arvore
    for nome in ("UserLocalConfigStore", "Software", "Valve", "Steam"):
        no = _filho(no, nome, criar)
        if no is None: return None
    apps = _filho(no, "apps", criar)
    return None if apps is None else _filho(apps, str(appid), criar)

def arquivos():
    home = os.path.expanduser("~")
    fs = glob.glob(os.path.join(home, ".local/share/Steam/userdata/*/config/localconfig.vdf"))
    return [f for f in fs if not f.split("/userdata/")[1].startswith("0/")]

def steam_aberta():
    return subprocess.run(["pgrep", "-x", "steam"], stdout=subprocess.DEVNULL).returncode == 0

def fechar_steam(espera=90):
    subprocess.Popen(["steam", "-shutdown"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(espera):
        if not steam_aberta(): time.sleep(2); return True
        time.sleep(1)
    return False

def _esc(s): return s.replace("\\", "\\\\").replace('"', '\\"')
def _unesc(s): return s.replace('\\"', '"').replace("\\\\", "\\")

def ajustar(appid, adicionar, trecho):
    """Acrescenta (ou remove) `trecho` no inicio das opcoes de inicializacao do jogo, em todas as contas.
    Mantem o que o usuario ja tinha. Devolve a lista de (arquivo, antes, depois)."""
    feitos = []
    for f in arquivos():
        txt = open(f, encoding="utf-8", errors="surrogateescape").read()
        arv = carregar(txt)
        app = _app(arv, appid, criar=adicionar)
        if app is None: continue
        it = next((i for i in app if i[0].lower() == "launchoptions" and not isinstance(i[1], list)), None)
        antes = _unesc(it[1]) if it else ""
        base = antes.replace(trecho, "").strip()
        if adicionar:
            if "%command%" not in base: base = (base + " %command%").strip()
            depois = trecho + " " + base
        else:
            depois = "" if base == "%command%" else base
        if depois == antes: continue
        if it: it[1] = _esc(depois)
        else: app.append(["LaunchOptions", _esc(depois)])
        bk = f + ".antes_patch_bioshock"
        if not os.path.exists(bk): shutil.copyfile(f, bk)
        tmp = f + ".tmp"
        open(tmp, "w", encoding="utf-8", errors="surrogateescape").write(salvar(arv))
        os.replace(tmp, f)
        feitos.append((f, antes, depois))
    return feitos

def reabrir():
    """Volta ao Modo de Jogo no SteamOS (a Steam reabre sozinha); fora do SteamOS, reabre a Steam."""
    if shutil.which("steamos-session-select"):
        subprocess.Popen(["steamos-session-select", "gamescope"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return "modo de jogo"
    subprocess.Popen(["steam"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return "steam"
