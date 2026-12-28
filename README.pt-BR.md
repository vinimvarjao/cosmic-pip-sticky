# COSMIC PiP Sticky: Picture-in-Picture sempre no topo no desktop COSMIC

[English](README.md) · **Português (Brasil)**

Um serviço pequeno para o **desktop COSMIC** (Pop!_OS e outras distros) que deixa as **janelas Picture-in-Picture sempre visíveis, por cima das outras**, em todas as áreas de trabalho. Funciona com **YouTube** e **Google Meet** no Google Chrome.

- Sem root e sem instalar pacotes: um arquivo Python, só com a biblioteca padrão
- Reage a eventos: não fica verificando as janelas de tempos em tempos
- Usa a própria função de "janela fixa" (sticky) do COSMIC, via Wayland
- O PiP do Meet também sai do auto-tiling, porque janelas fixas ficam flutuando
- Uma janela PiP nova não fica com o teclado: o foco volta para a janela que você estava usando, e atalhos como Ctrl+Tab continuam funcionando

## Instalação

```bash
git clone https://github.com/vinimvarjao/cosmic-pip-sticky.git
```

```bash
./cosmic-pip-sticky/install.sh
```

O serviço começa na hora e volta a iniciar em toda sessão do COSMIC.

## Como deixar o Picture-in-Picture sempre no topo no COSMIC?

Instale este serviço. Ele observa as janelas novas e, quando uma é um PiP, pede ao compositor para fixá-la. Para fazer na mão, crie um atalho para "tornar janela fixa" nas configurações de teclado do COSMIC e aperte-o em cada PiP novo.

## Por que a janela PiP fica atrás das outras no Linux com COSMIC?

No Wayland, o COSMIC enxerga o PiP do navegador como uma janela comum e não tem uma regra própria para ele. Veja [cosmic-epoch#1526](https://github.com/pop-os/cosmic-epoch/issues/1526).

## Por que o popup do Google Meet entra no tiling?

O Meet usa *Document Picture-in-Picture*: uma pequena página com participantes e botões, com o nome da reunião como título. Com o auto-tiling ligado, o COSMIC a encaixa como qualquer janela. Ao ser fixada, ela passa a flutuar.

## O que foi testado?

| Caso | Situação |
|---|---|
| Pop!_OS 26.04, sessão COSMIC 1.12.0 | Testado |
| PiP do YouTube no Google Chrome | Testado |
| PiP do Google Meet no Google Chrome | Testado em uma reunião |
| PiP de vídeo no Firefox | Reconhecido pelo título, não testado |
| Meet no Chromium, Brave, Edge ou como app web instalado | Sem suporte |
| Por cima de janelas em tela cheia | Não testado |

## Por que a janela PiP abre no centro-superior?

É onde o COSMIC coloca uma janela flutuante nova. Este serviço não a move: não encontramos um jeito de um programa escolher a posição. Arraste para onde quiser.

## Problemas

Veja o que o serviço está fazendo (ele nunca registra títulos de janelas):

```bash
journalctl --user -u cosmic-pip-sticky -f
```

Se o seu navegador der outro nome à janela PiP, defina uma expressão regular com `systemctl --user edit cosmic-pip-sticky`:

```ini
[Service]
Environment="PIP_REGEX=^(picture[- ]in[- ]picture|seu título)$"
```

Depois rode `systemctl --user restart cosmic-pip-sticky`. Uma janela que você desfixar na mão não é fixada de novo.

## Desinstalação

```bash
./cosmic-pip-sticky/uninstall.sh
```

## Licença

[MIT](LICENSE)
