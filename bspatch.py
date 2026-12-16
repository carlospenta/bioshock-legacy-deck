#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BioShock 1 e 2 (Legacy Edition) - Traducao PT-BR + Steam Deck
Instalador para Linux / Steam Deck (roda direto no Konsole, sem PC).
O idioma do menu segue o idioma da Steam (portugues ou ingles); force com --pt ou --en.
Em ingles, so instala os botoes e o controle do Deck (sem traducao).

Uso:  python3 bspatch.py [completo|instalar|traducao|deck|status|reverter|hdr|hdr-remover|original] [--sim] [--pt|--en]
Sem argumentos abre o menu.
"""
import csv, glob, hashlib, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import steamcfg

AQUI = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.join(AQUI, "arquivos")
HDR = os.path.join(AQUI, "hdr")
BKDIR = "Backup_PatchDeck"
OLDDIRS = ["Backup_Original", "Backup_Botoes_Original", "Backup_ControleDeck_Original"]
JOGOS = ["BioShock Remastered", "BioShock 2 Remastered"]
HDR_MARCA = ".hdr_patch_bioshock"
HDR_MARCAS_ANTIGAS = [".hdr_patch_carlos"]  # versoes anteriores do script de HDR

def hdr_instalado(d):
    return any(os.path.isfile(os.path.join(d, m)) for m in [HDR_MARCA] + HDR_MARCAS_ANTIGAS)
LUMA_URL = "https://github.com/Filoppi/Luma-Framework/releases/latest/download/Luma-BioShock_Series-x32.zip"
HDR_TRECHO = 'WINEDLLOVERRIDES="dxgi=n,b" DXVK_HDR=1'
HDR_OPCOES = HDR_TRECHO + " %command%"
APPID_BS1 = 409710
REABRIR_STEAM = False

def detectar_idioma():
    if "--pt" in sys.argv: return "pt"
    if "--en" in sys.argv: return "en"
    env = os.environ.get("BS_LANG", "").lower()
    if env in ("pt", "en"): return env
    import re
    home = os.path.expanduser("~")
    for f in (os.path.join(home, ".steam/registry.vdf"), os.path.join(home, ".local/share/Steam/registry.vdf")):
        try:
            m = re.search(r'"language"\s+"([^"]+)"', open(f, encoding="utf-8", errors="ignore").read(), re.I)
            if m: return "pt" if m.group(1).lower() in ("brazilian", "portuguese") else "en"
        except OSError: pass
    return "pt" if os.environ.get("LANG", "").lower().startswith("pt") else "en"

L = detectar_idioma()
def t(pt, en): return pt if L == "pt" else en
ITENS_EN = {"Botoes do Deck": "Steam Deck buttons", "Controle do Deck (carregamento)": "Deck controller (loading)",
            "Controle do Deck (menu)": "Deck controller (controls)", "Traducao (config)": "Translation (config)",
            "Traducao (legendas)": "Translation (subtitles)", "Traducao (textos)": "Translation (text)"}
def nome_item(i): return i if L == "pt" else ITENS_EN.get(i, i)

CORES = sys.stdout.isatty()
def cor(c, t): return f"\033[{c}m{t}\033[0m" if CORES else t
VERDE, AMARELO, VERMELHO, CIANO, CINZA = "32", "33", "31", "36", "90"

def versao():
    try: return open(os.path.join(AQUI, "VERSAO")).read().strip()
    except OSError: return "?"

def md5(p):
    if not os.path.isfile(p): return "AUSENTE"
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def lista(s): return (s or "").split()

def bibliotecas():
    home = os.path.expanduser("~")
    libs = [os.path.join(home, ".local/share/Steam/steamapps"), os.path.join(home, ".steam/steam/steamapps")]
    for vdf in (os.path.join(home, ".local/share/Steam/steamapps/libraryfolders.vdf"),
                os.path.join(home, ".steam/steam/steamapps/libraryfolders.vdf")):
        try:
            for l in open(vdf, encoding="utf-8", errors="ignore"):
                l = l.strip()
                if l.startswith('"path"'):
                    libs.append(os.path.join(l.split('"')[3], "steamapps"))
        except OSError: pass
    for pat in ("/run/media/*/steamapps", "/run/media/*/*/steamapps", "/run/media/*/*/*/steamapps"):
        libs += glob.glob(pat)
    vistos, out = set(), []
    for l in libs:
        r = os.path.realpath(l)
        if r not in vistos and os.path.isdir(r): vistos.add(r); out.append(r)
    return out

def achar_jogos():
    res = {}
    for g in JOGOS:
        for l in bibliotecas():
            d = os.path.join(l, "common", g)
            if os.path.isdir(os.path.join(d, "ContentBaked")): res[g] = d; break
    return res

def manifesto():
    with open(os.path.join(AQUI, "manifesto.csv"), encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))

def conferir_pacote(man):
    ruins = [f"{m['jogo']}/{m['arquivo']}" for m in man
             if md5(os.path.join(ARQ, m["jogo"], m["arquivo"])) != m["md5_nosso"]]
    if ruins:
        print(cor(VERMELHO, t("Arquivos do pacote faltando ou corrompidos (baixe de novo):", "Package files missing or corrupted (download again):")))
        for r in ruins: print("  " + r)
        sys.exit(1)

def inventario(m, d):
    nome = os.path.basename(m["arquivo"])
    return {"atual": md5(os.path.join(d, m["arquivo"])),
            "bk": md5(os.path.join(d, BKDIR, m["arquivo"])),
            "old": [(os.path.join(od, nome), md5(os.path.join(d, od, nome))) for od in OLDDIRS]}

def planejar(m, inv, visual, apenas_visual=False):
    if m["so_deck"] == "1" and not visual: return None
    if apenas_visual and m["tipo"] != "visual": return None
    orig, ant, a = lista(m["md5_originais"]), lista(m["md5_anteriores"]), inv["atual"]
    r = {"m": m, "acao": "", "bksrc": None, "nota": "", "aviso": False, "res": ""}
    if a == m["md5_nosso"]: r["acao"] = "ok"; return r
    if a != "AUSENTE" and a in orig: r["bksrc"] = m["arquivo"]
    elif inv["bk"] == "AUSENTE":
        old = next((rel for rel, h in inv["old"] if h in orig), None)
        if old: r["bksrc"] = old
        elif a != "AUSENTE" and a not in ant: r["bksrc"] = m["arquivo"]
    if a == "AUSENTE":
        if m["tipo"] == "legenda": r["acao"] = "instalar"
        else: r.update(acao="pular", aviso=True, nota=t("arquivo nao existe no jogo", "file not found in the game"))
        return r
    if a in orig: r["acao"] = "instalar"; return r
    if a in ant: r.update(acao="instalar", nota=t("versao antiga do patch atualizada", "older patch version updated")); return r
    if m["tipo"] == "legenda": r["acao"] = "instalar"
    elif m["tipo"] == "texto":
        r.update(acao="instalar", aviso=True, nota=t("o arquivo do jogo nao era o original conhecido (traducao antiga ou "
                 "atualizacao da 2K). Traducao aplicada; se aparecer texto em ingles, o jogo atualizou.",
                 "the game file was not the known original (old translation or a 2K update). Applied anyway."))
    else:
        r.update(acao="pular", aviso=True, nota=t("a 2K mudou este arquivo (atualizacao do jogo). NAO foi substituido "
                 "para nao quebrar o jogo; este item precisa ser refeito para a nova versao.",
                 "2K changed this file (game update). It was NOT replaced to avoid breaking the game; "
                 "this item needs an update of the patch."))
    return r

def planejar_reverter(m, inv, filtro):
    if filtro == "visual" and m["tipo"] != "visual": return None
    if filtro == "traducao" and m["tipo"] == "visual": return None
    r = {"m": m, "acao": "ok", "bksrc": None, "nota": "", "aviso": False, "res": ""}
    nosso = inv["atual"] == m["md5_nosso"] or inv["atual"] in lista(m["md5_anteriores"])
    if inv["bk"] != "AUSENTE" and nosso: r["acao"] = "restaurar"
    elif filtro == "original" and nosso and m["tipo"] == "legenda": r["acao"] = "apagar"
    elif nosso and m["tipo"] != "legenda":
        r.update(acao="pular", aviso=True, nota=t("sem backup. Use 'Verificar integridade dos arquivos' na Steam.",
                 "no backup. Use 'Verify integrity of game files' in Steam."))
    return r

def copiar_seguro(src, dst, alvo):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + ".patchtmp"
    shutil.copyfile(src, tmp); os.replace(tmp, dst)
    if md5(dst) != alvo: raise RuntimeError(t("conferencia depois da copia falhou", "post-copy check failed"))

def executar(jogos, planos, sim):
    for x in planos:
        if x["acao"] not in ("instalar", "restaurar", "apagar") or sim: continue
        m, d = x["m"], jogos[x["m"]["jogo"]]
        dst, bk = os.path.join(d, m["arquivo"]), os.path.join(d, BKDIR, m["arquivo"])
        try:
            if x["acao"] == "apagar":
                os.remove(dst)
            elif x["acao"] == "instalar":
                if x["bksrc"]:
                    os.makedirs(os.path.dirname(bk), exist_ok=True)
                    shutil.copyfile(os.path.join(d, x["bksrc"]), bk + ".tmp"); os.replace(bk + ".tmp", bk)
                copiar_seguro(os.path.join(ARQ, m["jogo"], m["arquivo"]), dst, m["md5_nosso"])
            else:
                copiar_seguro(bk, dst, md5(bk))
            x["res"] = "OK"
        except Exception as e:
            x["res"] = t(f"ERRO: {e} (o jogo esta aberto?)", f"ERRO: {e} (is the game running?)")
            try: os.remove(dst + ".patchtmp")
            except OSError: pass

def resumo(planos, sim):
    print()
    grupos = {}
    for x in planos: grupos.setdefault((x["m"]["jogo"], x["m"]["item"]), []).append(x)
    for (jogo, item), g in grupos.items():
        erros = [x for x in g if x["res"].startswith("ERRO")]
        avisos = [x for x in g if x["aviso"]]
        feitos = [x for x in g if x["res"] == "OK"]
        pend = [x for x in g if x["acao"] in ("instalar", "restaurar", "apagar") and not x["res"]]
        if erros: c, s = VERMELHO, t("ERRO", "ERROR")
        elif avisos: c, s = AMARELO, t("ATENCAO", "WARNING")
        elif feitos: c, s = VERDE, t(f"atualizado ({len(feitos)} arquivo(s))", f"updated ({len(feitos)} file(s))")
        elif pend:
            c = AMARELO
            s = t(f"{'seria atualizado' if sim else 'precisa atualizar'} ({len(pend)} arquivo(s))",
                  f"{'would be updated' if sim else 'needs update'} ({len(pend)} file(s))")
        else: c, s = VERDE, t("ok, ja estava em dia", "ok, already up to date")
        print(cor(c, f"  {jogo:<22} {nome_item(item):<32} {s}"))
        for x in g:
            n = os.path.basename(x["m"]["arquivo"])
            if x["res"].startswith("ERRO"): print(cor(VERMELHO, f"      {n}: {x['res']}"))
            if x["nota"]: print(cor(AMARELO if x["aviso"] else CINZA, f"      {n}: {x['nota']}"))

def processar(modo, visual=True, filtro="tudo", sim=False, apenas_visual=False):
    man = manifesto(); conferir_pacote(man)
    jogos = achar_jogos()
    for g in JOGOS:
        print(f"  {g}: {jogos[g]}" if g in jogos else cor(CINZA, t(f"  {g}: nao instalado (pulando)", f"  {g}: not installed (skipping)")))
    if not jogos: print(cor(AMARELO, t("Nenhum BioShock encontrado neste aparelho.", "No BioShock found on this device."))); return jogos, []
    planos = []
    for m in man:
        if m["jogo"] not in jogos: continue
        inv = inventario(m, jogos[m["jogo"]])
        p = planejar_reverter(m, inv, filtro) if modo == "reverter" else planejar(m, inv, visual, apenas_visual)
        if p: planos.append(p)
    if modo != "status": executar(jogos, planos, sim)
    resumo(planos, sim or modo == "status")
    if modo == "status": hdr_status(jogos)
    return jogos, planos

# ---------------- HDR (BioShock 1, Deck OLED) ----------------
def hdr(adicionar):
    jogos = achar_jogos()
    if "BioShock Remastered" not in jogos: print(cor(AMARELO, t("BioShock 1 nao encontrado.", "BioShock 1 not found."))); return
    d = os.path.join(jogos["BioShock Remastered"], "Build", "Final")
    if not os.path.isdir(d): print(cor(VERMELHO, t(f"Pasta nao encontrada: {d}", f"Folder not found: {d}"))); return
    if adicionar:
        if os.path.isfile(os.path.join(d, "dxgi.dll")) and not hdr_instalado(d):
            os.replace(os.path.join(d, "dxgi.dll"), os.path.join(d, "dxgi.dll.antes_do_hdr"))
        print(t("Baixando o Luma HDR do repositorio oficial (Filoppi/Luma-Framework)...",
                "Downloading Luma HDR from the official repository (Filoppi/Luma-Framework)..."))
        try:
            luma = baixar_luma()
        except Exception as e:
            print(cor(VERMELHO, t(f"Nao consegui baixar o Luma HDR ({e}). Confira a internet e tente de novo.",
                                  f"Could not download Luma HDR ({e}). Check your connection and try again."))); return
        import zipfile
        with zipfile.ZipFile(luma) as z:
            nomes = [n for n in z.namelist() if not n.endswith("/")]
            if "dxgi.dll" not in nomes or "Luma-BioShock Series.addon" not in nomes:
                os.remove(luma)
                print(cor(VERMELHO, t("O pacote oficial do Luma mudou de formato; o HDR nao foi instalado. Avise nas issues do projeto.",
                                      "The official Luma package changed format; HDR was not installed. Please open an issue."))); return
            z.extractall(d)
        os.remove(luma)
        if not os.path.isfile(os.path.join(d, "ReShade.ini")): shutil.copyfile(os.path.join(HDR, "ReShade.ini"), os.path.join(d, "ReShade.ini"))
        open(os.path.join(d, ".hdr_arquivos_luma"), "w").write("\n".join(nomes) + "\n")
        open(os.path.join(d, HDR_MARCA), "w").write("instalado pelo patch\n")
        print(cor(VERDE, t("HDR instalado (Luma HDR + ReShade, pacote oficial).", "HDR installed (Luma HDR + ReShade, official package).")))
        auto = opcoes_steam(True)
        print(cor(AMARELO, t("\nNo modo de jogo:", "\nIn Game Mode:")))
        print(t(" - Confira se o HDR do Deck esta ligado: Configuracoes > Tela > Ativar HDR.",
                " - Make sure the Deck's HDR is on: Settings > Display > Enable HDR."))
        if not auto:
            print(t(" - BioShock > engrenagem > Propriedades > Opcoes de inicializacao, cole:",
                    " - BioShock > gear > Properties > Launch Options, paste:"))
            print(cor(VERDE, "      " + HDR_OPCOES))
        print(t(" - Deixe o brilho do proprio BioShock no padrao.", " - Keep BioShock's own brightness at default."))
        print(cor(CINZA, t(" - Opcional: para ajustar o brilho do HDR, mapeie um botao traseiro (L4) para a tecla Home no\n"
                           "   layout de controle do BioShock. Ela abre o menu do ReShade > Add-ons > Luma.",
                           " - Optional: to tune HDR brightness, map a back button (L4) to the Home key in BioShock's\n"
                           "   controller layout. It opens the ReShade menu > Add-ons > Luma.")))
    else:
        if not hdr_instalado(d): print(t("O HDR nao esta instalado.", "HDR is not installed.")); return
        lista_luma = os.path.join(d, ".hdr_arquivos_luma")
        extras = []
        if os.path.isfile(lista_luma): extras = [l.strip() for l in open(lista_luma) if l.strip()]
        for f in ["dxgi.dll", "Luma-BioShock Series.addon", "ReShade.ini", "ReShade.log", "ReShade.log1", HDR_MARCA, ".hdr_arquivos_luma"] + HDR_MARCAS_ANTIGAS + extras:
            try: os.remove(os.path.join(d, f))
            except OSError: pass
        for pasta in ["Luma", "reshade-shaders"] + sorted({e.split("/")[0] for e in extras if "/" in e}):
            shutil.rmtree(os.path.join(d, pasta), ignore_errors=True)
        if os.path.isfile(os.path.join(d, "dxgi.dll.antes_do_hdr")):
            os.replace(os.path.join(d, "dxgi.dll.antes_do_hdr"), os.path.join(d, "dxgi.dll"))
        print(cor(VERDE, t("HDR removido.", "HDR removed.")))
        if not opcoes_steam(False):
            print(cor(AMARELO, t("Apague as Opcoes de inicializacao do BioShock (Propriedades > Geral).",
                                 "Clear BioShock's Launch Options (Properties > General).")))

def hdr_status(jogos):
    if "BioShock Remastered" not in jogos: return
    d = os.path.join(jogos["BioShock Remastered"], "Build", "Final")
    on = hdr_instalado(d)
    print(cor(VERDE if on else CINZA, f"  {'BioShock Remastered':<22} {'HDR (Luma + ReShade)':<32} "
              + (t("instalado", "installed") if on else t("nao instalado", "not installed"))))

def completo(com_hdr, sim=False, apenas_visual=False):
    processar("instalar", visual=True, sim=sim, apenas_visual=apenas_visual)
    if com_hdr and not sim:
        print(); hdr(True)

def estado_original():
    print(cor(CIANO, t("Voltando ao estado original (remove traducao, botoes, controle do Deck e HDR)...",
                       "Restoring the original game (removes translation, Deck buttons, controller screens and HDR)...")))
    hdr(False)
    print()
    jogos, planos = processar("reverter", filtro="original")
    if not jogos: return
    falhas = [x for x in planos if x["res"].startswith("ERRO") or (x["aviso"] and x["acao"] == "pular")]
    if falhas:
        print(cor(AMARELO, t("\nAlguns arquivos nao puderam voltar pelo backup. Para garantir o original, use na Steam:",
                             "\nSome files could not be restored from backup. To be sure, use in Steam:")))
        print(cor(AMARELO, t("  BioShock > Propriedades > Arquivos instalados > Verificar integridade dos arquivos",
                             "  BioShock > Properties > Installed Files > Verify integrity of game files")))
        print(cor(CINZA, t("  (o backup em Backup_PatchDeck foi mantido)", "  (the Backup_PatchDeck folder was kept)")))
        return
    for g, d in jogos.items():
        shutil.rmtree(os.path.join(d, BKDIR), ignore_errors=True)
    print(cor(VERDE, t("\nPronto: jogos de volta ao original e backups apagados.", "\nDone: games restored to original and backups removed.")))

def opcoes_steam(adicionar):
    """Configura (ou tira) as opcoes de inicializacao do BioShock 1 sozinho. Devolve True se conseguiu."""
    global REABRIR_STEAM
    if not steamcfg.arquivos():
        print(cor(AMARELO, t("Nao achei a configuracao da Steam; as opcoes de inicializacao precisam ser feitas a mao.",
                             "Steam config not found; launch options must be set manually.")))
        return False
    reabrir = False
    if steamcfg.steam_aberta():
        print(cor(AMARELO, t("\nFechando a Steam por alguns segundos para gravar as opcoes de inicializacao...",
                             "\nClosing Steam for a few seconds to save the launch options...")))
        if not steamcfg.fechar_steam():
            print(cor(AMARELO, t("A Steam nao fechou a tempo.", "Steam did not close in time.")))
            return False
        reabrir = True
    try:
        feitos = steamcfg.ajustar(APPID_BS1, adicionar, HDR_TRECHO)
    except Exception as e:
        print(cor(VERMELHO, t(f"Nao consegui gravar a configuracao da Steam ({e}).", f"Could not write Steam config ({e}).")))
        return False
    msg = t("Opcoes de inicializacao do BioShock configuradas.", "BioShock launch options set.") if adicionar \
        else t("Opcoes de inicializacao do HDR removidas.", "HDR launch options removed.")
    print(cor(VERDE, msg + (t(" (ja estavam certas)", " (already set)") if not feitos else "")))
    if reabrir: REABRIR_STEAM = True
    return True

def finalizar():
    """Se a Steam foi fechada, volta ao Modo de Jogo (SteamOS) ou reabre a Steam no fim de tudo."""
    if not REABRIR_STEAM: return
    import time
    print(cor(CIANO, t("\nTudo pronto. Voltando ao Modo de Jogo em 5 segundos (Ctrl+C para ficar no Modo Desktop)...",
                       "\nAll done. Returning to Game Mode in 5 seconds (Ctrl+C to stay in Desktop Mode)...")))
    try: time.sleep(5)
    except KeyboardInterrupt:
        print(t("\nOk. Abra a Steam ou volte ao Modo de Jogo quando quiser.", "\nOk. Open Steam or return to Game Mode whenever you like.")); return
    steamcfg.reabrir()

def baixar_luma():
    import tempfile, urllib.request, zipfile
    fd, tmp = tempfile.mkstemp(suffix=".zip"); os.close(fd)
    req = urllib.request.Request(LUMA_URL, headers={"User-Agent": "bioshock-legacy-deck"})
    with urllib.request.urlopen(req, timeout=60) as r, open(tmp, "wb") as f: shutil.copyfileobj(r, f)
    if not zipfile.is_zipfile(tmp): raise RuntimeError("zip invalido / invalid zip")
    return tmp

# ---------------- menu ----------------
def pergunta(txt, padrao=""):
    try: return input(txt).strip() or padrao
    except EOFError: return "0"

def menu_pt():
    print(cor(CIANO, f"=== BioShock Legacy PT-BR + Steam Deck (versao {versao()}) ==="))
    print("Feche o BioShock antes de continuar.\n")
    print("  1 - Instalar/atualizar COMPLETO (traducao + botoes e controle do Deck + HDR no BioShock 1)")
    print("  2 - Instalar/atualizar tudo, sem HDR")
    print("  3 - Instalar/atualizar so a traducao")
    print("  4 - Ver o status (nao altera nada)")
    print("  5 - HDR no BioShock 1 (Deck OLED) - adicionar")
    print("  6 - HDR no BioShock 1 - remover")
    print("  7 - Reverter uma parte (so botoes/controle ou so traducao)")
    print("  8 - Voltar ao estado ORIGINAL (remove tudo, inclusive o HDR)")
    print("  0 - Sair")
    op = pergunta("Opcao (Enter = 1): ", "1"); print()
    if op == "1": completo(True)
    elif op == "2": completo(False)
    elif op == "3": processar("instalar", visual=False)
    elif op == "4": processar("status")
    elif op == "5": hdr(True)
    elif op == "6": hdr(False)
    elif op == "7":
        f = pergunta("O que reverter? 1 = so botoes/controle do Deck, 2 = so traducao: ")
        if f in ("1", "2"): processar("reverter", filtro={"1": "visual", "2": "traducao"}[f])
        else: print("Opcao invalida."); return
    elif op == "8":
        if pergunta("Isto desfaz TUDO o que o patch instalou. Confirma? (s/N): ").lower() != "s": print("Cancelado."); return
        estado_original()
    else: return
    print(cor(CINZA, "\nDeixe o idioma do jogo em ingles nas propriedades da Steam. Rode de novo sempre que a Steam atualizar o BioShock."))

def menu_en():
    print(cor(CIANO, f"=== BioShock Legacy - Steam Deck edition (version {versao()}) ==="))
    print("Close BioShock before continuing.\n")
    print("  1 - Install/update COMPLETE (Steam Deck buttons + Deck controller screens + HDR on BioShock 1)")
    print("  2 - Install/update Steam Deck buttons and controller screens (no HDR)")
    print("  3 - Show status (changes nothing)")
    print("  4 - HDR on BioShock 1 (Deck OLED) - add")
    print("  5 - HDR on BioShock 1 - remove")
    print("  6 - Restore the ORIGINAL game (removes everything, HDR included)")
    print("  0 - Exit")
    op = pergunta("Option (Enter = 1): ", "1"); print()
    if op == "1": completo(True, apenas_visual=True)
    elif op == "2": completo(False, apenas_visual=True)
    elif op == "3": processar("status")
    elif op == "4": hdr(True)
    elif op == "5": hdr(False)
    elif op == "6":
        if pergunta("This undoes EVERYTHING the patch installed. Continue? (y/N): ").lower() != "y": print("Cancelled."); return
        estado_original()
    else: return
    print(cor(CINZA, "\nRun it again whenever Steam updates BioShock."))

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; sim = "--sim" in sys.argv
    av = L == "en"
    acoes = {"completo": lambda: completo(True, sim, apenas_visual=av), "instalar": lambda: completo(False, sim, apenas_visual=av),
             "deck": lambda: completo(False, sim, apenas_visual=True),
             "original": estado_original, "traducao": lambda: processar("instalar", False, sim=sim),
             "status": lambda: processar("status"), "reverter": lambda: processar("reverter", sim=sim),
             "hdr": lambda: hdr(True), "hdr-remover": lambda: hdr(False)}
    if a and a[0] in acoes: acoes[a[0]]()
    elif a: print(__doc__); sys.exit(0)
    else: (menu_pt if L == "pt" else menu_en)()
    finalizar()
