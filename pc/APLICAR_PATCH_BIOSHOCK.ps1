# =====================================================================
#  Patch BioShock 1 e 2 Remastered (Legacy Edition) - carlospenta
#  Traducao PT-BR + botoes do Steam Deck + controle do Steam Deck
#
#  Rode sempre que a Steam atualizar o BioShock. O script:
#   - confere arquivo por arquivo e so troca o que estiver diferente;
#   - faz backup do original antes de trocar (pasta Backup_PatchDeck no jogo);
#   - pula o jogo que nao estiver instalado, sem dar erro;
#   - se a 2K mudou um arquivo de interface, NAO substitui (para nao quebrar
#     o jogo) e avisa no final.
#
#  No Steam Deck, antes (Modo Desktop > Konsole):  sudo systemctl start sshd
# =====================================================================
$ErrorActionPreference = "Continue"
$VERSAO = "2026-12-18d"
$Raiz = $PSScriptRoot
$Arq = Join-Path $Raiz "arquivos"
if (-not (Test-Path (Join-Path $Raiz "manifesto.csv"))) { $Raiz = Split-Path $Raiz; $Arq = Join-Path $Raiz "arquivos" }
$BKDIR = "Backup_PatchDeck"
$OLDDIRS = @("Backup_Original", "Backup_Botoes_Original", "Backup_ControleDeck_Original")
$IpFile = Join-Path $Raiz "ip_do_deck.txt"
$SshOpt = @("-o", "StrictHostKeyChecking=accept-new", "-o", "ConnectTimeout=10")

function Sair($msg) { if ($msg) { Write-Host $msg -ForegroundColor Red }; Write-Host ""; Read-Host "Enter para fechar"; exit }
function Win($rel) { return ($rel -replace '/', '\') }
function Lista($s) { if ([string]::IsNullOrWhiteSpace($s)) { return @() }; return @($s.Trim() -split '\s+') }
function Md5Local($p) {
    if (Test-Path -LiteralPath $p -PathType Leaf) { return (Get-FileHash -LiteralPath $p -Algorithm MD5).Hash.ToLower() }
    return "AUSENTE"
}

Write-Host "=== Patch BioShock Steam Deck / PT-BR (versao $VERSAO) ===" -ForegroundColor Cyan
if (-not (Test-Path (Join-Path $Raiz "manifesto.csv"))) { Sair "manifesto.csv nao encontrado ao lado do script." }
$Man = @(Import-Csv (Join-Path $Raiz "manifesto.csv") -Delimiter ";")

# ---------- 1. confere a propria pasta do patch ----------
Write-Host "Conferindo os arquivos do patch..."
$ruins = @()
foreach ($m in $Man) {
    $p = Join-Path $Arq (Join-Path $m.jogo (Win $m.arquivo))
    if ((Md5Local $p) -ne $m.md5_nosso) { $ruins += "$($m.jogo)\$(Win $m.arquivo)" }
}
if ($ruins.Count -gt 0) { Sair ("Arquivos do patch faltando ou corrompidos (copie a pasta de novo):`n  " + ($ruins -join "`n  ")) }

# ---------- decisao (igual para PC e Deck) ----------
function Planejar($m, $inv, $visual) {
    if ($m.so_deck -eq "1" -and -not $visual) { return $null }
    $orig = Lista $m.md5_originais; $ant = Lista $m.md5_anteriores; $a = $inv.Atual
    $r = [pscustomobject]@{ M = $m; Acao = ""; BkSrc = "-"; Nota = ""; Aviso = $false; Resultado = "" }
    if ($a -eq $m.md5_nosso) { $r.Acao = "ok"; return $r }
    # de onde tirar o backup do original
    if ($a -ne "AUSENTE" -and $orig -contains $a) { $r.BkSrc = $m.arquivo }
    elseif ($inv.Bk -ne "AUSENTE") { $r.BkSrc = "-" }
    else {
        $old = $inv.Old | Where-Object { $orig -contains $_.Md5 } | Select-Object -First 1
        if ($old) { $r.BkSrc = $old.Rel }
        elseif ($a -ne "AUSENTE" -and -not ($ant -contains $a)) { $r.BkSrc = $m.arquivo }
    }
    if ($a -eq "AUSENTE") {
        if ($m.tipo -eq "legenda") { $r.Acao = "instalar" }
        else { $r.Acao = "pular"; $r.Aviso = $true; $r.Nota = "arquivo nao existe no jogo" }
        return $r
    }
    if ($orig -contains $a) { $r.Acao = "instalar"; return $r }
    if ($ant -contains $a) { $r.Acao = "instalar"; $r.Nota = "versao antiga do patch atualizada"; return $r }
    switch ($m.tipo) {
        "legenda" { $r.Acao = "instalar" }
        "texto" {
            $r.Acao = "instalar"; $r.Aviso = $true
            $r.Nota = "o arquivo do jogo nao era o original conhecido (traducao antiga ou atualizacao da 2K). Traducao aplicada; se aparecer texto em ingles ou faltando, o jogo atualizou e a traducao precisa ser refeita."
        }
        default {
            $r.Acao = "pular"; $r.Aviso = $true
            $r.Nota = "o jogo mudou este arquivo (provavel atualizacao da 2K). NAO foi substituido para nao quebrar o jogo; este item precisa ser refeito para a nova versao."
        }
    }
    return $r
}
function PlanoReverter($m, $inv, $filtro) {
    if ($filtro -eq "visual" -and $m.tipo -ne "visual") { return $null }
    if ($filtro -eq "traducao" -and $m.tipo -eq "visual") { return $null }
    $r = [pscustomobject]@{ M = $m; Acao = ""; BkSrc = "-"; Nota = ""; Aviso = $false; Resultado = "" }
    $nosso = ($inv.Atual -eq $m.md5_nosso) -or ((Lista $m.md5_anteriores) -contains $inv.Atual)
    if ($inv.Bk -ne "AUSENTE" -and $nosso) { $r.Acao = "restaurar" }
    elseif ($inv.Bk -ne "AUSENTE" -and $inv.Atual -ne $inv.Bk) { $r.Acao = "ok"; $r.Nota = "" }
    elseif ($nosso -and $m.tipo -ne "legenda") {
        $r.Acao = "pular"; $r.Aviso = $true; $r.Nota = "sem backup. Use 'Verificar integridade dos arquivos' na Steam."
    } else { $r.Acao = "ok" }
    return $r
}

function Resumo($titulo, $planos) {
    Write-Host ""; Write-Host "---- $titulo ----" -ForegroundColor Cyan
    foreach ($g in ($planos | Group-Object { $_.M.jogo + "|" + $_.M.item })) {
        $jogo, $item = $g.Name -split '\|'
        $erros = @($g.Group | Where-Object { $_.Resultado -like "ERRO*" })
        $avisos = @($g.Group | Where-Object { $_.Aviso })
        $feitos = @($g.Group | Where-Object { $_.Resultado -eq "OK" })
        $pend = @($g.Group | Where-Object { $_.Acao -in @("instalar", "restaurar") -and -not $_.Resultado })
        if ($erros.Count) { $cor = "Red"; $txt = "ERRO" }
        elseif ($avisos.Count) { $cor = "Yellow"; $txt = "ATENCAO" }
        elseif ($feitos.Count) { $cor = "Green"; $txt = "atualizado ($($feitos.Count) arquivo(s))" }
        elseif ($pend.Count) { $cor = "Yellow"; $txt = "precisa atualizar ($($pend.Count) arquivo(s))" }
        else { $cor = "Green"; $txt = "ok, ja estava em dia" }
        Write-Host ("  {0,-22} {1,-32} {2}" -f $jogo, $item, $txt) -ForegroundColor $cor
        foreach ($x in @($g.Group | Where-Object { $_.Resultado -like "ERRO*" -or $_.Aviso })) {
            $n = Split-Path ($x.M.arquivo) -Leaf
            if ($x.Resultado -like "ERRO*") { Write-Host "      $n : $($x.Resultado)" -ForegroundColor Red }
            if ($x.Nota) { Write-Host "      $n : $($x.Nota)" -ForegroundColor Yellow }
        }
    }
}

# ---------- PC ----------
function JogosPC {
    $libs = New-Object System.Collections.ArrayList
    try { $sp = (Get-ItemProperty "HKCU:\Software\Valve\Steam" -ErrorAction Stop).SteamPath } catch { $sp = $null }
    if ($sp) {
        [void]$libs.Add((Join-Path ($sp -replace '/', '\') "steamapps"))
        $vdf = Join-Path ($sp -replace '/', '\') "steamapps\libraryfolders.vdf"
        if (Test-Path $vdf) {
            foreach ($l in (Select-String -Path $vdf -Pattern '"path"\s+"([^"]+)"')) {
                [void]$libs.Add((Join-Path ($l.Matches[0].Groups[1].Value -replace '\\\\', '\') "steamapps"))
            }
        }
    }
    [void]$libs.Add("C:\Program Files (x86)\Steam\steamapps"); [void]$libs.Add("D:\SteamLibrary\steamapps")
    $res = @{}
    foreach ($g in @("BioShock Remastered", "BioShock 2 Remastered")) {
        foreach ($l in $libs) { $d = Join-Path $l "common\$g"; if (Test-Path -LiteralPath (Join-Path $d "ContentBaked")) { $res[$g] = $d; break } }
    }
    return $res
}
function InventarioPC($jogos) {
    $inv = @{}
    foreach ($m in $Man) {
        $d = $jogos[$m.jogo]; if (-not $d) { continue }
        $n = Split-Path (Win $m.arquivo) -Leaf
        $old = @(); foreach ($od in $OLDDIRS) { $old += [pscustomobject]@{ Rel = "$od/$n"; Md5 = (Md5Local (Join-Path $d "$od\$n")) } }
        $inv[$m.jogo + "|" + $m.arquivo] = [pscustomobject]@{
            Atual = (Md5Local (Join-Path $d (Win $m.arquivo)))
            Bk    = (Md5Local (Join-Path $d (Join-Path $BKDIR (Win $m.arquivo))))
            Old   = $old }
    }
    return $inv
}
function ExecutarPC($jogos, $planos) {
    foreach ($x in $planos) {
        if ($x.Acao -notin @("instalar", "restaurar")) { continue }
        $d = $jogos[$x.M.jogo]; $dst = Join-Path $d (Win $x.M.arquivo)
        $bk = Join-Path $d (Join-Path $BKDIR (Win $x.M.arquivo))
        try {
            if ($x.Acao -eq "instalar") {
                $src = Join-Path $Arq (Join-Path $x.M.jogo (Win $x.M.arquivo)); $alvoMd5 = $x.M.md5_nosso
                if ($x.BkSrc -ne "-") {
                    New-Item -ItemType Directory -Force (Split-Path $bk) | Out-Null
                    Copy-Item -LiteralPath (Join-Path $d (Win $x.BkSrc)) -Destination $bk -Force -ErrorAction Stop
                }
            } else { $src = $bk; $alvoMd5 = Md5Local $bk }
            New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
            Copy-Item -LiteralPath $src -Destination "$dst.patchtmp" -Force -ErrorAction Stop
            Move-Item -LiteralPath "$dst.patchtmp" -Destination $dst -Force -ErrorAction Stop
            if ((Md5Local $dst) -ne $alvoMd5) { throw "conferencia depois da copia falhou" }
            $x.Resultado = "OK"
        } catch {
            $x.Resultado = "ERRO: $($_.Exception.Message) (o jogo esta aberto?)"
            Remove-Item -LiteralPath "$dst.patchtmp" -Force -ErrorAction SilentlyContinue
        }
    }
}

# ---------- Steam Deck ----------
$BashBase = @'
achar(){ for b in "$HOME/.local/share/Steam/steamapps/common" /run/media/*/steamapps/common /run/media/*/*/steamapps/common /run/media/*/*/*/steamapps/common; do if [ -d "$b/$1/ContentBaked" ]; then echo "$b/$1"; return 0; fi; done; return 0; }
md(){ if [ -f "$1" ]; then md5sum "$1" | cut -d' ' -f1; else echo AUSENTE; fi; }
'@
function Sh($alvo, $script) {
    $script = ($script -replace "`r", "") + "`n# fim`n"
    $out = $script | & ssh @SshOpt $alvo "bash -s" 2>&1
    return @($out | ForEach-Object { "$_" })
}
function ConectarDeck {
    $padrao = ""; if (Test-Path $IpFile) { $padrao = (Get-Content $IpFile -TotalCount 1).Trim() }
    if ($padrao) { $ip = Read-Host "IP do Steam Deck (Enter = $padrao)" } else { $ip = Read-Host "IP do Steam Deck (no Deck: Configuracoes > Internet > sua rede)" }
    if ([string]::IsNullOrWhiteSpace($ip)) { $ip = $padrao }
    if ([string]::IsNullOrWhiteSpace($ip)) { Write-Host "IP nao informado." -ForegroundColor Red; return $null }
    $alvo = "deck@$ip"
    if (-not (Get-Command ssh -ErrorAction SilentlyContinue)) { Write-Host "O Windows nao tem o cliente SSH. Instale em Configuracoes > Apps > Recursos opcionais > Cliente OpenSSH." -ForegroundColor Red; return $null }
    $chave = Join-Path $HOME ".ssh\id_ed25519"
    if (-not (Test-Path $chave)) {
        New-Item -ItemType Directory -Force (Split-Path $chave) | Out-Null
        cmd /c "ssh-keygen -t ed25519 -q -N `"`" -f `"$chave`"" | Out-Null
    }
    for ($t = 0; $t -lt 2; $t++) {
        $e = (& ssh @SshOpt -o BatchMode=yes $alvo "echo PATCH_OK" 2>&1 | ForEach-Object { "$_" }) -join "`n"
        if ($e -match "PATCH_OK") { Set-Content -Path $IpFile -Value $ip; return $alvo }
        if ($e -match "IDENTIFICATION HAS CHANGED") { & ssh-keygen -R $ip 2>&1 | Out-Null; continue }
        if ($e -match "Permission denied") {
            Write-Host "Primeira vez: configurando acesso sem senha. Digite a senha do usuario deck UMA vez:" -ForegroundColor Yellow
            $pub = (Get-Content "$chave.pub" -TotalCount 1).Trim()
            & ssh @SshOpt $alvo "mkdir -p ~/.ssh && chmod 700 ~/.ssh && echo '$pub' >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"
            continue
        }
        Write-Host "Nao consegui conectar no Deck ($ip):" -ForegroundColor Red
        Write-Host "  $e"
        Write-Host "  Confira: Deck ligado e na mesma rede, IP certo, e no Konsole do Deck: sudo systemctl start sshd" -ForegroundColor Yellow
        return $null
    }
    $e = (& ssh @SshOpt -o BatchMode=yes $alvo "echo PATCH_OK" 2>&1 | ForEach-Object { "$_" }) -join "`n"
    if ($e -match "PATCH_OK") { Set-Content -Path $IpFile -Value $ip; return $alvo }
    Write-Host "Acesso sem senha nao funcionou; o script vai pedir a senha algumas vezes." -ForegroundColor Yellow
    $e = (& ssh @SshOpt $alvo "echo PATCH_OK" 2>&1 | ForEach-Object { "$_" }) -join "`n"
    if ($e -match "PATCH_OK") { Set-Content -Path $IpFile -Value $ip; return $alvo }
    Write-Host "Nao consegui entrar no Deck: $e" -ForegroundColor Red; return $null
}
function InventarioDeck($alvo) {
    $s = $BashBase + "`n" + 'for G in "BioShock Remastered" "BioShock 2 Remastered"; do echo "JOGO|$G|$(achar "$G")"; done' + "`n"
    $s += 'q(){ J=$(achar "$1"); [ -z "$J" ] && return 0; echo "ARQ|$1|$2|$(md "$J/$2")|$(md "$J/' + $BKDIR + '/$2")|$(md "$J/' + $OLDDIRS[0] + '/$3")|$(md "$J/' + $OLDDIRS[1] + '/$3")|$(md "$J/' + $OLDDIRS[2] + '/$3")"; }' + "`n"
    foreach ($m in $Man) { $s += "q `"$($m.jogo)`" `"$($m.arquivo)`" `"$(Split-Path (Win $m.arquivo) -Leaf)`"`n" }
    $jogos = @{}; $inv = @{}
    foreach ($l in (Sh $alvo $s)) {
        $p = $l -split '\|'
        if ($p[0] -eq "JOGO" -and $p.Count -ge 3 -and $p[2]) { $jogos[$p[1]] = $p[2] }
        if ($p[0] -eq "ARQ" -and $p.Count -ge 8) {
            $n = Split-Path (Win $p[2]) -Leaf
            $old = @(); for ($i = 0; $i -lt 3; $i++) { $old += [pscustomobject]@{ Rel = "$($OLDDIRS[$i])/$n"; Md5 = $p[5 + $i] } }
            $inv[$p[1] + "|" + $p[2]] = [pscustomobject]@{ Atual = $p[3]; Bk = $p[4]; Old = $old }
        }
    }
    return @($jogos, $inv)
}
function ExecutarDeck($alvo, $planos) {
    $fazer = @($planos | Where-Object { $_.Acao -in @("instalar", "restaurar") })
    if ($fazer.Count -eq 0) { return }
    $s = $BashBase + "`n"
    $s += 'inst(){ G="$1"; R="$2"; T="$HOME/bspatch/$3"; NV="$4"; BS="$5"; J=$(achar "$G"); D="$J/$R"; K="$J/' + $BKDIR + '/$R"' + "`n"
    $s += '  [ -n "$J" ] || { echo "RES|$G|$R|ERRO: jogo nao encontrado"; return; }' + "`n"
    $s += '  [ "$(md "$T")" = "$NV" ] || { echo "RES|$G|$R|ERRO: arquivo chegou corrompido, rode de novo"; return; }' + "`n"
    $s += '  if [ "$BS" != "-" ]; then mkdir -p "$(dirname "$K")" && cp -p "$J/$BS" "$K.tmp" && mv -f "$K.tmp" "$K" || { echo "RES|$G|$R|ERRO: falha no backup, nada alterado"; return; }; fi' + "`n"
    $s += '  mkdir -p "$(dirname "$D")" && cp "$T" "$D.patchtmp" && mv -f "$D.patchtmp" "$D" || { rm -f "$D.patchtmp"; echo "RES|$G|$R|ERRO: falha ao copiar"; return; }' + "`n"
    $s += '  if [ "$(md "$D")" = "$NV" ]; then echo "RES|$G|$R|OK"; else echo "RES|$G|$R|ERRO: conferencia falhou"; fi; }' + "`n"
    $s += 'rest(){ G="$1"; R="$2"; J=$(achar "$G"); K="$J/' + $BKDIR + '/$R"; D="$J/$R"' + "`n"
    $s += '  [ -n "$J" ] && [ -f "$K" ] || { echo "RES|$G|$R|ERRO: backup nao encontrado"; return; }' + "`n"
    $s += '  cp "$K" "$D.patchtmp" && mv -f "$D.patchtmp" "$D" && echo "RES|$G|$R|OK" || { rm -f "$D.patchtmp"; echo "RES|$G|$R|ERRO: falha ao restaurar"; }; }' + "`n"
    $envio = @($fazer | Where-Object { $_.Acao -eq "instalar" })
    if ($envio.Count) {
        $mb = [math]::Round((($envio | ForEach-Object { (Get-Item -LiteralPath (Join-Path $Arq (Join-Path $_.M.jogo (Win $_.M.arquivo)))).Length } | Measure-Object -Sum).Sum) / 1MB, 1)
        Write-Host "Enviando $($envio.Count) arquivo(s) para o Deck ($mb MB)..."
        & ssh @SshOpt $alvo "rm -rf ~/bspatch && mkdir -p ~/bspatch" 2>&1 | Out-Null
    }
    $i = 0
    foreach ($x in $fazer) {
        if ($x.Acao -eq "instalar") {
            $i++; $src = Join-Path $Arq (Join-Path $x.M.jogo (Win $x.M.arquivo))
            Write-Host "  $($x.M.jogo): $(Split-Path (Win $x.M.arquivo) -Leaf)"
            & scp @SshOpt -q $src "${alvo}:bspatch/$i" 2>&1 | Out-Null
            $s += "inst `"$($x.M.jogo)`" `"$($x.M.arquivo)`" $i $($x.M.md5_nosso) `"$($x.BkSrc)`"`n"
        } else { $s += "rest `"$($x.M.jogo)`" `"$($x.M.arquivo)`"`n" }
    }
    $s += 'rm -rf "$HOME/bspatch"' + "`n"
    Write-Host "Aplicando no Deck..."
    $res = @{}
    foreach ($l in (Sh $alvo $s)) { $p = $l -split '\|', 4; if ($p[0] -eq "RES" -and $p.Count -eq 4) { $res[$p[1] + "|" + $p[2]] = $p[3] } }
    foreach ($x in $fazer) {
        $k = $x.M.jogo + "|" + $x.M.arquivo
        if ($res.ContainsKey($k)) { $x.Resultado = $res[$k] } else { $x.Resultado = "ERRO: sem resposta do Deck (conexao caiu?)" }
    }
}

# ---------- fluxo ----------
function Processar($onde, $modo, $visual, $filtro) {
    if ($onde -eq "deck") {
        $alvo = ConectarDeck; if (-not $alvo) { return }
        Write-Host "Lendo os arquivos do Deck..."
        $r = InventarioDeck $alvo; $jogos = $r[0]; $inv = $r[1]; $titulo = "STEAM DECK"
    } else {
        $jogos = JogosPC; Write-Host "Lendo os arquivos do PC..."; $inv = InventarioPC $jogos; $titulo = "ESTE PC"
    }
    foreach ($g in @("BioShock Remastered", "BioShock 2 Remastered")) {
        if ($jogos[$g]) { Write-Host "  $g : $($jogos[$g])" } else { Write-Host "  $g : nao instalado (pulando)" -ForegroundColor DarkYellow }
    }
    $planos = @()
    foreach ($m in $Man) {
        $k = $m.jogo + "|" + $m.arquivo; if (-not $inv.ContainsKey($k)) { continue }
        if ($modo -eq "reverter") { $p = PlanoReverter $m $inv[$k] $filtro } else { $p = Planejar $m $inv[$k] $visual }
        if ($p) { $planos += $p }
    }
    if ($planos.Count -eq 0) { Write-Host "Nenhum BioShock encontrado aqui." -ForegroundColor Yellow; return }
    if ($modo -ne "status") {
        if ($onde -eq "deck") { ExecutarDeck $alvo $planos } else { ExecutarPC $jogos $planos }
    }
    Resumo $titulo $planos
    if (@($planos | Where-Object { $_.Aviso -and $_.Acao -eq "pular" -and $_.M.tipo -ne "legenda" -and $modo -ne "reverter" }).Count) {
        Write-Host ""
        Write-Host "  Algum arquivo foi atualizado pela 2K e ficou como esta. O resto foi aplicado." -ForegroundColor Yellow
        Write-Host "  Para refazer esses itens, guarde os arquivos novos do jogo e peca a atualizacao do patch." -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "O que voce quer fazer?"
Write-Host "  1 - Instalar/atualizar no Steam Deck (traducao + botoes e controle do Deck)"
Write-Host "  2 - Instalar/atualizar neste PC (traducao)"
Write-Host "  3 - Os dois"
Write-Host "  4 - So ver o status (nao altera nada)"
Write-Host "  5 - Reverter (voltar aos arquivos originais)"
$op = Read-Host "Opcao (Enter = 1)"; if (-not $op) { $op = "1" }
switch ($op) {
    "1" { Processar "deck" "instalar" $true $null }
    "2" {
        $v = (Read-Host "Instalar tambem os botoes e o controle do Deck no PC? (s/N)") -match '^[sS]'
        Processar "pc" "instalar" $v $null
    }
    "3" { Processar "deck" "instalar" $true $null; Processar "pc" "instalar" $false $null }
    "4" {
        $w = Read-Host "Onde? 1 = Deck, 2 = PC, 3 = os dois (Enter = 3)"; if (-not $w) { $w = "3" }
        if ($w -in @("1", "3")) { Processar "deck" "status" $true $null }
        if ($w -in @("2", "3")) { Processar "pc" "status" $false $null }
    }
    "5" {
        $w = Read-Host "Onde? 1 = Deck, 2 = PC, 3 = os dois"
        $f = Read-Host "O que? 1 = tudo, 2 = so botoes/controle do Deck, 3 = so traducao"
        $filtro = switch ($f) { "2" { "visual" } "3" { "traducao" } default { "tudo" } }
        if ($w -in @("1", "3")) { Processar "deck" "reverter" $true $filtro }
        if ($w -in @("2", "3")) { Processar "pc" "reverter" $true $filtro }
    }
    default { Write-Host "Opcao invalida." }
}
Write-Host ""
Write-Host "Lembrete: deixe o idioma do jogo em ingles nas propriedades da Steam." -ForegroundColor DarkGray
Sair $null
