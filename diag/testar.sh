#!/usr/bin/env bash
# Teste de versoes da traducao do BioShock 1 (Localizedint.lbf) no Steam Deck
J="$(find ~/.local/share/Steam/steamapps/common /run/media -maxdepth 5 -type d -name 'BioShock Remastered' 2>/dev/null | head -1)"
[ -n "$J" ] || { echo "BioShock Remastered nao encontrado"; exit 1; }
P="$J/ContentBaked/pc"; B="$J/Backup_PatchDeck/ContentBaked/pc"
URL="https://raw.githubusercontent.com/carlospenta/bioshock-legacy-deck/diagnostico/diag"
declare -A ARQ=( [1]="v2_Localizedint.lbf" [2]="Localizedint_antes_maiusculas.lbf" [3]="v3_Localizedint.lbf" [4]="v4_Localizedint.lbf" )
declare -A MD5=( [1]="1ce5d5224cffe8595a18849c43328a4d" [2]="0aa45dd47b087dab15817f720b746247" [3]="be8764760a6c805095b36d9cfe1fbb7d" [4]="42f3503eff21c6075dde8189b50b700d" )
echo "Jogo: $J"
echo "Arquivo atual: $(md5sum "$P/Localizedint.lbf" | cut -c1-32)"
echo
echo "  1 - Traducao de 16/12 (manha)"
echo "  2 - Traducao de 16/12 (antes do ajuste de maiusculas)"
echo "  3 - Traducao de 13/12 (tarde)"
echo "  4 - Traducao de 13/12 (primeira versao Legacy)"
echo "  5 - Versao atual do patch (5810...)"
echo "  6 - Original em ingles (do backup)"
echo "  7 - Guardar o log do Proton e o diagnostico em ~/bs_diag"
read -rp "Opcao: " op
case "$op" in
  [1-4]) curl -fL -o /tmp/lbf_teste.lbf "$URL/${ARQ[$op]}" || exit 1
         [ "$(md5sum /tmp/lbf_teste.lbf | cut -c1-32)" = "${MD5[$op]}" ] || { echo "download corrompido"; exit 1; }
         cp /tmp/lbf_teste.lbf "$P/Localizedint.lbf" && echo "OK: versao $op instalada. Abra o jogo.";;
  5) curl -fL -o /tmp/lbf_teste.lbf "https://raw.githubusercontent.com/carlospenta/bioshock-legacy-deck/main/arquivos/BioShock%20Remastered/ContentBaked/pc/Localizedint.lbf" && cp /tmp/lbf_teste.lbf "$P/Localizedint.lbf" && echo "OK: versao atual instalada.";;
  6) cp "$B/Localizedint.lbf" "$P/Localizedint.lbf" && echo "OK: original instalado.";;
  7) mkdir -p ~/bs_diag; cp -f ~/steam-409710.log ~/bs_diag/ 2>/dev/null && echo "log copiado" || echo "sem log: coloque PROTON_LOG=1 %command% nas opcoes de inicializacao e abra o jogo uma vez"
     { date; echo "$J"; grep -h buildid "$J/../../appmanifest_409710.acf"; md5sum "$P"/ConfigINI.IBF "$P"/Localizedint.lbf "$B"/* 2>&1; } > ~/bs_diag/info.txt; echo "OK: ~/bs_diag";;
  *) echo "nada feito";;
esac
