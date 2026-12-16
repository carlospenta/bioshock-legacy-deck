# BioShock 1 e 2 Legacy Edition: PT-BR + Steam Deck

**[🇧🇷 Português](#portugues) · [🇺🇸 English](#english)**

<a id="portugues"></a>

Patch para **BioShock: Legacy Edition** e **BioShock 2: Legacy Edition** (Steam) que deixa os jogos com cara de versão nativa do Steam Deck, em português do Brasil:

- **Tradução PT-BR revisada e adaptada à Legacy Edition.** Inclui legendas, diários, menus, dicas de loading e textos novos da Legacy. Também corrige erros de tradução, frases literais e nomes trocados. Os nomes próprios de lugares ficam no original: Neptune's Bounty, Fort Frolic, Fontaine Futuristics, Pauper's Drop etc.
- **BioShock 2:** os 191 objetivos de missão que continuavam em inglês nas traduções disponíveis agora estão traduzidos, incluindo os da DLC Minerva's Den.
- **Botões do Steam Deck.** Os ícones de Xbox são trocados pelos glifos oficiais da Steam para o Deck: A/B/X/Y, L1/R1, L2/R2, View, Menu, analógicos e D-pad. Vale para os dois jogos.
- **Controle do Steam Deck** na tela de controles e nas telas de loading do BioShock 1.
- **"Não desligue o Steam Deck"** no aviso de salvamento.
- **HDR nativo no BioShock 1** para o Steam Deck OLED. É opcional e usa ReShade com o mod Luma HDR.
- **Seguro:** antes de trocar qualquer arquivo, o patch faz backup do original. Ele só substitui o que estiver diferente, tem opção de reverter e não mexe em nada se a 2K atualizar um arquivo de interface.

| Botões do Deck (BioShock 1) | Botões do Deck (BioShock 2) |
|---|---|
| ![](imagens/preview_botoes_deck_bioshock1.png) | ![](imagens/preview_botoes_deck_bioshock2.png) |

![Controle do Steam Deck nas telas do jogo](imagens/preview_controle_deck.jpg)


---

## Instalar no Steam Deck (sem PC)

1. Feche o BioShock.
2. Entre no **Modo Desktop** (botão STEAM > Energia > Mudar para o Modo Desktop).
3. Abra o **Konsole** e cole:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/carlospenta/bioshock-legacy-deck/main/instalar.sh)
```

O script baixa a versão mais recente, encontra os jogos sozinho (inclusive no cartão SD) e abre o menu:

```
  1 - Instalar/atualizar COMPLETO (traducao + botoes e controle do Deck + HDR no BioShock 1)
  2 - Instalar/atualizar tudo, sem HDR
  3 - Instalar/atualizar so a traducao
  4 - Ver o status (nao altera nada)
  5 - HDR no BioShock 1 (Deck OLED) - adicionar
  6 - HDR no BioShock 1 - remover
  7 - Reverter uma parte (so botoes/controle ou so traducao)
  8 - Voltar ao estado ORIGINAL (remove tudo, inclusive o HDR)
```

O menu aparece no idioma da Steam. Se a sua Steam estiver em inglês, acrescente `--pt` no fim do comando para ver as opções em português.

Para pular o menu, passe a opção no fim do comando, por exemplo `... instalar.sh) completo`. As opções são `completo`, `instalar` (tudo sem HDR), `traducao`, `status`, `hdr`, `hdr-remover` e `original`.

> **Depois de instalar:** deixe o idioma do jogo em **inglês** (Steam > BioShock > Propriedades > Idioma). A tradução substitui o texto em inglês.

> **Quando a Steam atualizar o BioShock:** rode o mesmo comando de novo. O patch confere arquivo por arquivo e reaplica só o necessário.

## HDR no Steam Deck OLED (BioShock 1)

Escolha a opção **1** (completo) ou a **5** (só o HDR). O instalador faz tudo sozinho. Ele coloca os arquivos, fecha a Steam por alguns segundos para configurar as opções de inicialização do BioShock e, no fim, volta sozinho ao Modo de Jogo.

- Confira se o HDR do Deck está ligado: Configurações > Tela > **Ativar HDR**.
- Deixe o brilho do próprio BioShock no padrão. É ele que deixa a imagem acinzentada.
- Opcional: para ajustar o brilho do HDR, mapeie um botão traseiro (por exemplo, L4) para a tecla **Home** no layout de controle do BioShock. Ela abre o menu do ReShade, em Add-ons > Luma.

A opção **6** remove o HDR e limpa as opções de inicialização.

## Configurações usadas no Deck de teste

O patch foi testado em um **Steam Deck OLED** com o BioShock 1 nesta configuração. Ela renderiza o jogo acima da resolução da tela (supersampling), o que reduz o serrilhado, e segura 45 FPS estáveis mesmo em áreas pesadas como o Arcadia.

| Ajuste | Valor |
|---|---|
| Resolução do jogo | 1920x1200 (supersampling) |
| Limite de FPS | 45 |
| Taxa de atualização | 90 Hz |
| TDP | 10 W |
| Modo de dimensionamento | Automático |
| Filtro de dimensionamento | Linear |
| HDR | Ligado (Luma HDR, opção 1 do instalador) |

**Passo a passo:**

1. Na Biblioteca, abra o BioShock > engrenagem > **Propriedades > Geral > Resolução do jogo** e escolha **1920x1200**.
2. Abra o jogo e, nas opções de vídeo, escolha a resolução **1920x1200**. Se ela não aparecer, feche o jogo e abra de novo.
3. Com o jogo aberto, aperte o botão **...** e vá na aba **Desempenho** (ícone da bateria). Ative **Usar perfil por jogo**, para que isso valha só para o BioShock.
4. Ajuste **Limite de FPS: 45**, **Taxa de atualização: 90 Hz** e **TDP: 10 W**. Com 45 FPS em 90 Hz, cada quadro fica o mesmo tempo na tela e o movimento fica mais liso.
5. Ainda em Desempenho, deixe **Modo de dimensionamento: Automático** e **Filtro de dimensionamento: Linear**. FSR, NIS e Pixel servem para ampliar a imagem e não ajudam quando ela é reduzida.

Com 9 W de TDP o FPS já caía em áreas pesadas, então 10 W é o mínimo para essa resolução. Se quiser mais bateria, use **1600x1000**: o serrilhado melhora menos, mas dá para baixar o TDP.

## Instalar no PC (Windows)

1. Nesta página, clique em **Code > Download ZIP** e extraia.
2. Entre na pasta `pc` e rode `EXECUTAR_PATCH.bat`.

No PC, o menu também permite instalar no Steam Deck pela rede (via SSH), para quem prefere fazer tudo pelo computador.

## Reverter

- **Opção 8, voltar ao estado original:** remove tudo o que o patch instalou (tradução, botões, controle do Deck e HDR), restaura os arquivos originais a partir do backup e, se tudo der certo, apaga a pasta de backup `Backup_PatchDeck`. As opções de inicialização do HDR também são removidas.
- **Opção 7:** reverte só uma parte, só os botões e o controle do Deck ou só a tradução.
- **Pela Steam:** Propriedades > Arquivos instalados > **Verificar integridade dos arquivos** também devolve os arquivos originais.

## Compatibilidade

- Steam, BioShock: Legacy Edition e BioShock 2: Legacy Edition (atualização de dezembro de 2026).
- Steam Deck (LCD e OLED) e Windows. Deve funcionar em qualquer Linux com Steam.
- Se a 2K mudar os arquivos de interface numa atualização futura, o patch **não** os substitui e avisa, para não quebrar o jogo. A tradução continua sendo aplicada.

## Contribuir

Achou um erro de tradução ou teve problema na instalação? Abra uma [issue](../../issues/new/choose). Veja também o [CONTRIBUTING.md](CONTRIBUTING.md).

## Créditos

- **Tradução original:** [Tribo Gamer](https://tribogamer.com) / [Central de Traduções](https://www.centraldetraducoes.net.br).
  - BioShock: MJay (tradução e revisão), H3rdell (testes) e Tom Evin (ferramentas).
  - BioShock 2: MJay e a equipe de tradutores e revisores da Tribo Gamer.
- **Revisão, modificações e versão Steam Deck:** [carlospenta](https://github.com/carlospenta). Inclui a revisão da tradução para a Legacy Edition, os objetivos do BioShock 2, os botões e o controle do Steam Deck, o HDR e o instalador.
- **Glifos dos botões:** Valve (ícones oficiais do Steam Input).
- **HDR:** [Luma HDR para BioShock](https://www.nexusmods.com/bioshock/mods/94), de Pumbo e Filoppi ([Luma Framework](https://github.com/Filoppi/Luma-Framework)), com o [ReShade](https://reshade.me), de crosire. Nenhum dos dois é distribuído aqui: o instalador baixa o pacote oficial na hora de instalar o HDR.

BioShock é marca registrada da Take-Two Interactive / 2K. Este é um projeto de fãs, sem fins lucrativos e sem afiliação com a 2K ou a Valve. É necessário ter o jogo original na Steam.

---

<a id="english"></a>

## English

**[🇧🇷 Português](#portugues)**

**BioShock: Legacy Edition and BioShock 2: Legacy Edition, Steam Deck edition.** The language-neutral part of this patch works for any player:

- **Steam Deck buttons in both games.** The Xbox icons the Legacy Edition still shows on the Deck are replaced by the official Steam Deck glyphs (A/B/X/Y, L1/R1, L2/R2, View, Menu, sticks and D-pad).
- **Steam Deck controller** on the controls screen and the loading screens of BioShock 1, instead of an Xbox controller.
- **Native HDR on BioShock 1 for the Steam Deck OLED** (optional), using the official Luma HDR + ReShade package.
- **Installs on the Deck itself, no PC needed,** with automatic backup, status and a full restore option.

Your game text stays in English: the translation is only installed in Portuguese mode.

### Install

1. Close BioShock and switch to **Desktop Mode** (STEAM button > Power > Switch to Desktop).
2. Open **Konsole** and paste:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/carlospenta/bioshock-legacy-deck/main/instalar.sh)
```

The menu follows your Steam language. If your Steam is in English, it shows:

```
  1 - Install/update COMPLETE (Steam Deck buttons + Deck controller screens + HDR on BioShock 1)
  2 - Install/update Steam Deck buttons and controller screens (no HDR)
  3 - Show status (changes nothing)
  4 - HDR on BioShock 1 (Deck OLED) - add
  5 - HDR on BioShock 1 - remove
  6 - Restore the ORIGINAL game (removes everything, HDR included)
```

To force the language, add `--en` or `--pt` at the end of the command.

**HDR:** the installer sets the launch options by itself. It closes Steam for a few seconds and then returns to Game Mode. Just make sure the Deck's HDR is on (Settings > Display > Enable HDR). Optionally, map a back button to the **Home** key in BioShock's controller layout to open the ReShade menu and tune brightness (Add-ons > Luma).

Run it again whenever Steam updates BioShock. Option 6 (or Steam's "Verify integrity of game files") brings the game back to its original state.

### Settings used on the test Deck

Tested on a **Steam Deck OLED** running BioShock 1 with these settings. The game renders above the screen resolution (supersampling) for less aliasing, and holds a steady 45 FPS even in heavy areas like Arcadia.

| Setting | Value |
|---|---|
| Game resolution | 1920x1200 (supersampling) |
| Framerate limit | 45 |
| Refresh rate | 90 Hz |
| TDP | 10 W |
| Scaling mode | Auto |
| Scaling filter | Linear |
| HDR | On (Luma HDR, installer option 1) |

**Step by step:**

1. In your Library, open BioShock > gear > **Properties > General > Game resolution** and pick **1920x1200**.
2. Launch the game and select **1920x1200** in its video options. If it's not listed, close the game completely and start it again.
3. With the game running, press the **...** button and open the **Performance** tab (battery icon). Turn on **Use per-game profile** so this only applies to BioShock.
4. Set **Framerate limit: 45**, **Refresh rate: 90 Hz** and **TDP: 10 W**. At 45 FPS on 90 Hz every frame stays on screen for the same time, so motion is smoother.
5. Still in Performance, set **Scaling mode: Auto** and **Scaling filter: Linear**. FSR, NIS and Pixel are meant for upscaling and don't help when the image is downscaled.

At 9 W the framerate already dropped in heavy areas, so 10 W is the minimum at this resolution. For longer battery life, use **1600x1000**: less anti-aliasing benefit, but you can lower the TDP.
