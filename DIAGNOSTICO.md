# Diagnóstico: BioShock 1 fecha ao abrir no Deck

Modo Desktop → Konsole. Em cada passo: copie o bloco (botão de copiar no canto do bloco), cole no Konsole com **Ctrl+Shift+V** e aperte Enter. Depois volte ao Modo Jogo e abra o BioShock.

## Passo 1 · Testar com a config original

Volta só o `ConfigINI.IBF` para o original do jogo. Os textos continuam traduzidos. O arquivo do patch fica guardado em `~/ConfigINI_patch.IBF`.

```bash
cd "$(find ~/.local/share/Steam/steamapps/common /run/media -maxdepth 5 -type d -name 'BioShock Remastered' 2>/dev/null | head -1)" && pwd && P=ContentBaked/pc && B=Backup_PatchDeck/ContentBaked/pc && cp -n $P/ConfigINI.IBF ~/ConfigINI_patch.IBF && cp $B/ConfigINI.IBF $P/ConfigINI.IBF && echo PRONTO_PASSO_1
```

- **Abriu:** o culpado é o `ConfigINI.IBF`. Pode jogar assim. Faça o Passo 3.
- **Não abriu:** faça o Passo 2.

## Passo 2 · Testar com os textos originais

Põe de volta a config do patch e troca só o `Localizedint.lbf` (textos) pelo original.

```bash
cd "$(find ~/.local/share/Steam/steamapps/common /run/media -maxdepth 5 -type d -name 'BioShock Remastered' 2>/dev/null | head -1)" && pwd && P=ContentBaked/pc && B=Backup_PatchDeck/ContentBaked/pc && cp ~/ConfigINI_patch.IBF $P/ConfigINI.IBF && cp -n $P/Localizedint.lbf ~/Localizedint_patch.lbf && cp $B/Localizedint.lbf $P/Localizedint.lbf && echo PRONTO_PASSO_2
```

- **Abriu:** o culpado é o `Localizedint.lbf`. Faça o Passo 3.
- **Não abriu:** não é nenhum dos dois. Faça o Passo 3 mesmo assim.

## Passo 3 · Guardar o diagnóstico

Junta versão do jogo, somas dos arquivos e cópias numa pasta `~/bs_diag`. Não altera nada no jogo.

```bash
cd "$(find ~/.local/share/Steam/steamapps/common /run/media -maxdepth 5 -type d -name 'BioShock Remastered' 2>/dev/null | head -1)" && P=ContentBaked/pc && B=Backup_PatchDeck/ContentBaked/pc && mkdir -p ~/bs_diag && { date; pwd; grep -h buildid ../../appmanifest_409710.acf; md5sum $P/ConfigINI.IBF $P/Localizedint.lbf $B/* ~/ConfigINI_patch.IBF ~/Localizedint_patch.lbf Build/Final/*.exe 2>&1; ls -la $P $B; } > ~/bs_diag/info.txt 2>&1; cp -f ~/ConfigINI_patch.IBF ~/Localizedint_patch.lbf $B/ConfigINI.IBF ~/bs_diag/ 2>/dev/null; echo PRONTO_PASSO_3; head -20 ~/bs_diag/info.txt
```

## Testar versões da tradução (menu)

Abre um menu para trocar o arquivo de textos por versões anteriores da tradução (1 a 4), pela atual (5), pelo original (6), ou guardar o log (7). Teste uma por vez: escolha, abra o jogo, volte aqui.

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/carlospenta/bioshock-legacy-deck/diagnostico/diag/testar.sh)
```

Se nenhuma abrir: coloque `PROTON_LOG=1 %command%` nas opções de inicialização do BioShock, abra o jogo uma vez (vai fechar), rode o menu de novo e escolha 7.

## Desfazer este teste

Volta os dois arquivos para a versão do patch (como estava antes do Passo 1).

```bash
cd "$(find ~/.local/share/Steam/steamapps/common /run/media -maxdepth 5 -type d -name 'BioShock Remastered' 2>/dev/null | head -1)" && P=ContentBaked/pc && cp ~/ConfigINI_patch.IBF $P/ConfigINI.IBF; [ -f ~/Localizedint_patch.lbf ] && cp ~/Localizedint_patch.lbf $P/Localizedint.lbf; echo DESFEITO
```
