# COSMIC PiP Sticky: keep Picture-in-Picture always on top on COSMIC desktop

**English** · [Português (Brasil)](README.pt-BR.md)

A tiny background service for the **COSMIC desktop** (Pop!_OS and other distros) that makes **Picture-in-Picture windows stay on top** and follow you across workspaces. It works with **YouTube** and **Google Meet** in Google Chrome.

- No root, no packages to install: one Python file, standard library only
- Event driven: no polling
- Uses COSMIC's own "sticky window" feature over Wayland
- Meet's PiP also leaves the auto-tiling grid, because sticky windows float
- A new PiP window does not keep the keyboard: focus goes back to the window you were using, so shortcuts like Ctrl+Tab keep working

## Install

```bash
git clone https://github.com/vinimvarjao/cosmic-pip-sticky.git
```

```bash
./cosmic-pip-sticky/install.sh
```

The service starts right away and again with every COSMIC session.

## How do I keep Picture-in-Picture on top on COSMIC?

Install this service. It watches for new windows and, when one is a PiP window, asks the compositor to make it sticky. To do it by hand instead, bind a shortcut to "toggle sticky window" in COSMIC's keyboard settings and press it on each new PiP window.

## Why does the PiP window go behind other windows?

On Wayland, COSMIC sees the browser's PiP window as an ordinary window and has no built-in rule for it. See [cosmic-epoch#1526](https://github.com/pop-os/cosmic-epoch/issues/1526).

## Why does the Google Meet popup get tiled?

Meet uses *Document Picture-in-Picture*: a small web page with participants and buttons, titled after the meeting. With auto-tiling on, COSMIC tiles it like any other window. Making it sticky floats it.

## What was tested?

| Case | Status |
|---|---|
| Pop!_OS 26.04, COSMIC session 1.12.0 | Tested |
| YouTube PiP in Google Chrome | Tested |
| Google Meet PiP in Google Chrome | Tested with one meeting |
| Firefox video PiP | Matched by title, not tested |
| Meet in Chromium, Brave, Edge or an installed web app | Not supported |
| Over fullscreen windows | Not tested |

## Why does the PiP window open at the top center?

That is where COSMIC places a new floating window. This service does not move it: we found no way for a program to choose the position. Drag it where you want.

## Troubleshooting

See what the service is doing (it never logs window titles):

```bash
journalctl --user -u cosmic-pip-sticky -f
```

If your browser names its PiP window differently, set a regular expression with `systemctl --user edit cosmic-pip-sticky`:

```ini
[Service]
Environment="PIP_REGEX=^(picture[- ]in[- ]picture|your title)$"
```

Then run `systemctl --user restart cosmic-pip-sticky`. A window you unstick by hand is left alone.

## Uninstall

```bash
./cosmic-pip-sticky/uninstall.sh
```

## License

[MIT](LICENSE)
