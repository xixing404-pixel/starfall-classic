# Starfall Classic

**A self-contained, bilingual 2D planet sandbox with a dedicated procedural art collection.**

By **[xixing404-pixel](https://github.com/xixing404-pixel)**

[简体中文](README.zh-CN.md) · [Screenshot gallery](SHOWCASE.md) · [Asset provenance](ASSETS.md)

![Four fictional worlds: Azure, Rubra, Glacia and Luna](showcase/four-worlds.png)

![English desktop interface showing the fictional planet Azure](showcase/desktop-en.png)

Starfall Classic lets you explore four fictional worlds and experiment with six visual tools. Watch planetary integrity, simulated population and strike counts change as you play, then rebuild and start again. There is no score to beat: experiment at your own pace.

## Play locally

Keep [index.html](index.html) and its five WebP textures together in the same directory. Open the HTML file in a modern browser. No build step, server, account, API key, network connection or npm dependencies are required to play.

If you already have Python 3, you can optionally serve the directory over local loopback:

~~~sh
python -m http.server 8765 --bind 127.0.0.1
~~~

Then open `http://127.0.0.1:8765/?lang=en` or use `?lang=zh` for Simplified Chinese. Direct file opening supports the same query parameter. If no supported language is specified, the browser language determines the initial locale; the on-screen language button switches at any time without resetting game progress.

## Controls

| Action | Control |
| --- | --- |
| Apply a tool | Click or hold and drag on the planet; tap or drag with a touch pointer |
| Select a tool | Six buttons in the bottom dock, or keys 1–6 when the game has keyboard focus |
| Change planet | Previous / next buttons near the world name (resets the world) |
| Reset or rebuild | Reset button or R when the game has keyboard focus; Rebuild after destruction |
| Language, time speed, audio, fullscreen | Buttons in the top bar |
| Keyboard navigation | Tab / Shift+Tab between controls; Enter or Space activates a focused button |

The worlds are Azure, Rubra, Glacia and Luna. All planets, population values and effects are fictional simulation elements, not real-world models.

## Technical features

- A single HTML entry point with inline CSS, JavaScript and SVG icons.
- Canvas 2D rendering, five independently generated Classic WebP textures, responsive viewport layout.
- Browser-native Web Audio synthesis, initialized after interaction; optional mute.
- Chinese and English interface, live switching, localized numerical units and accessible control labels.
- Guarded asset loading and retry, fullscreen fallback, focus-aware shortcuts, pointer cancellation and safe-area support.

## Browser compatibility and limitations

| Environment | Verification |
| --- | --- |
| Chrome 159.0.8154.113 on Windows | Headless browser automation verified local gameplay and controls |
| Edge 159.0.4402.78 on Windows | Headless browser automation verified local gameplay and controls |
| Small portrait / landscape | Browser touch and viewport emulation (280×500 through 844×390 CSS px) |
| Firefox, WebKit / Safari, physical mobile devices | Not verified |

Chrome and Edge use Chromium; this does not establish cross-engine compatibility. Fullscreen and audio depend on browser policies and available APIs; the windowed game remains usable if these features are unavailable. Attacks still require a pointer or touch; keyboard navigation does not provide full pointer-free play. Screen-reader behavior, physical-device ergonomics, OS-level background recovery, audible sound quality and extended multi-hour stability have not been verified. Browser emulation is not a real device test.

## Procedural art and rights

The dedicated Classic art generator constructs planets and deep space mathematically, without external image inputs. Learn how to reproduce the assets in [GENERATING.md](GENERATING.md), and inspect the texture hashes and provenance in [ASSETS.md](ASSETS.md).

Game code and [generator](classic_art.py) · [GPL-3.0-only](LICENSE)  
Classic textures, artwork and screenshots · [CC BY-SA 4.0](LICENSE-ART.txt)

See [license scope and attribution](LICENSING.md) for file coverage, credit examples and brand use.

[More screenshots and artwork →](SHOWCASE.md)
