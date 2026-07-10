"""
crayondrift signaling server (optional)

This is the minimum a y-webrtc provider needs to bootstrap a peer-to-peer
connection. Once peers have exchanged offers, they talk directly — this
server never sees your drawing data.

Usage:
    pip install websockets
    python3 server.py --port 4444

In your frontend, pass signaling=['ws://your-host:4444'] to WebrtcProvider.
"""

import argparse
import asyncio
import json
import logging
from typing import Dict, Set

from websockets.asyncio.server import serve

log = logging.getLogger("crayondrift-signaling")


class SignalingServer:
    def __init__(self) -> None:
        # room_id -> set of websocket connections
        self.rooms: Dict[str, Set] = {}

    async def register(self, ws, room: str) -> None:
        self.rooms.setdefault(room, set()).add(ws)
        await self._broadcast_peers(room)

    async def unregister(self, ws, room: str) -> None:
        if room in self.rooms:
            self.rooms[room].discard(ws)
            if not self.rooms[room]:
                del self.rooms[room]
            else:
                await self._broadcast_peers(room)

    async def _broadcast_peers(self, room: str) -> None:
        """Send each peer a list of other peers in the same room."""
        if room not in self.rooms:
            return
        peers = list(self.rooms[room])
        for ws in peers:
            try:
                await ws.send(json.dumps({
                    "type": "peers",
                    "peers": [id(w) for w in peers if w is not ws],
                }))
            except Exception:
                pass

    async def relay(self, ws, room: str, message: str) -> None:
        """Forward a message to all other peers in the same room."""
        if room not in self.rooms:
            return
        for peer in list(self.rooms[room]):
            if peer is ws:
                continue
            try:
                await peer.send(message)
            except Exception:
                pass


async def handler(server: SignalingServer, ws):
    room = None
    try:
        async for raw in ws:
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                continue
            t = msg.get("type")
            if t == "subscribe":
                room = msg.get("room") or "default"
                await server.register(ws, room)
                log.info("subscribe room=%s peers=%d", room, len(server.rooms.get(room, [])))
            elif t in ("publish", "signal", "offer", "answer", "candidate"):
                if room is None:
                    continue
                await server.relay(ws, room, raw)
    except Exception as e:
        log.debug("ws closed: %s", e)
    finally:
        if room is not None:
            await server.unregister(ws, room)


def main() -> None:
    p = argparse.ArgumentParser(description="crayondrift WebRTC signaling server")
    p.add_argument("--host", default="0.0.0.0")
    p.add_argument("--port", type=int, default=4444)
    p.add_argument("--verbose", "-v", action="store_true")
    args = p.parse_args()
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO)

    server = SignalingServer()

    async def on_connect(ws):
        await handler(server, ws)

    async with serve(on_connect, args.host, args.port):
        log.info("crayondrift signaling on ws://%s:%d", args.host, args.port)
        asyncio.get_event_loop().run_forever()


if __name__ == "__main__":
    main()
