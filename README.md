# CrayonDrift

**A real-time collaborative whiteboard that runs in a single HTML file. No server, no build step, no install.**

Open `index.html` in two browser windows, share the URL hash, and both windows see the same drawing in real time. Peer-to-peer over WebRTC data channels using Yjs CRDTs. State survives reloads and reconnects.

```
┌────────────────────┐         ┌────────────────────┐
│  Window A: #paint  │ ◄─────► │  Window B: #paint  │
│   pen ●●○○          │   Yjs   │   pen ○○●●          │
│   shapes  ◇▢△      │   Y-webrtc│  shapes  △◇▢      │
└────────────────────┘         └────────────────────┘
            │                              │
            └────── all state in URL hash ──┘
                  (relay server optional)
```

## Why

- **Zero install** — one `index.html` you can email, drop in S3, or open from disk
- **Zero server required** — WebRTC peer-to-peer via public signaling; the only network call is the Yjs signaling handshake
- **CRDT-correct** — Yjs handles concurrent edits, offline draws, and merges them deterministically
- **Survives reloads** — drawing state is encoded into the URL hash, so you can bookmark a canvas
- **Freehand + shapes + text + sticky notes** — pen, rectangle, ellipse, line, arrow, text, sticky, eraser
- **Color palette + stroke width** — 12 swatches, 5 sizes
- **Undo/redo per user** — Yjs UndoManager scopes by origin
- **Export PNG** — flatten the canvas to a downloadable image

## Quick start

```bash
# Just open the file
open index.html

# Or serve it (recommended for WebRTC)
python3 -m http.server 8000
# then visit http://localhost:8000
```

In window A, click **Create room**. Copy the URL from your address bar (it'll look like `http://localhost:8000/#paint=abc123...`). Paste that URL into window B. Both windows are now synced.

The room ID is encoded in the URL — no central server, no signup, no accounts.

## What's in the box

```
crayondrift/
├── index.html         # entire app, ~600 lines
├── server.py          # optional: signaling server (y-webrtc signaling)
├── tests/
│   ├── test_codec.py  # URL hash round-trip
│   ├── test_state.py  # Yjs state merge correctness
│   └── test_geom.py   # bounding box / hit tests
├── examples/
│   └── embed.md       # iframe-embed snippet
└── README.md
```

The app is in `index.html`. The signaling server (`server.py`) is optional — Yjs can use any signaling URL. Public demo servers exist but for production you should host your own (the included `server.py` is 30 lines).

## How it works

1. **State**: All shapes are stored in a Yjs `Y.Array` of `Y.Map` objects, inside a `Y.Doc`.
2. **Sync**: The doc is broadcast over a Yjs `y-webrtc` provider. WebRTC peers discover each other through a signaling server (Yjs publishes a list of public ones, or you can host your own).
3. **Persistence**: On every change, the Yjs state vector is base64-encoded and written to `location.hash`. Refresh the page, and the canvas restores. Share the URL, and a peer joins.
4. **Rendering**: A `<canvas>` element. On every Yjs observe event, we re-render. Shapes are simple JSON: `{type, x, y, w, h, points, color, width, text}`.

## Draw API (for embedding)

```html
<iframe src="index.html" width="800" height="600"
        id="board" data-room="my-room"></iframe>
```

```js
// From the parent page
const board = document.getElementById('board');
board.contentWindow.postMessage({
  type: 'crayondrift:cmd',
  cmd: 'addShape',
  shape: { type: 'rect', x: 50, y: 50, w: 200, h: 100,
           color: '#ff6b6b', width: 3 }
}, '*');
```

Commands: `addShape`, `clear`, `setBackground`, `getState`.

## Tests

```bash
python3 -m pytest tests/ -v
```

The Python tests cover the URL codec, state vector logic, and geometry helpers. The actual canvas/CRDT logic is in `index.html` and runs in the browser.

## Limits

- 2-6 simultaneous peers works well (Yjs scales higher but WebRTC fanout gets expensive)
- Single canvas, no pages/zoom
- No auth — anyone with the room URL can join. Treat the URL like a password.
- WebRTC requires a signaling server on first connect. After handshake, peers are direct.

## License

MIT.
