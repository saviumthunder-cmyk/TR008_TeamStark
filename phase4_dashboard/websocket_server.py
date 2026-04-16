import asyncio
import websockets
import json

class RealtimeAlertServer:
    def __init__(self):
        self.connected_clients = set()
    
    async def register(self, websocket):
        self.connected_clients.add(websocket)
    
    async def unregister(self, websocket):
        self.connected_clients.remove(websocket)
    
    async def broadcast_alerts(self):
        while True:
            # Generate mock live alert
            alert = {
                "type": "new_alert",
                "data": {
                    "score": 0.95,
                    "severity": "Critical",
                    "template_id": "T001"
                }
            }
            if self.connected_clients:
                message = json.dumps(alert)
                await asyncio.gather(*[client.send(message) for client in self.connected_clients])
            await asyncio.sleep(5)
            
    async def handler(self, websocket, path):
        await self.register(websocket)
        try:
            async for message in websocket:
                print(f"Received feedback: {message}")
        finally:
            await self.unregister(websocket)
            
    async def start(self):
        print("Starting WebSocket Server on ws://localhost:8765")
        async with websockets.serve(self.handler, "localhost", 8765):
            await self.broadcast_alerts()

if __name__ == "__main__":
    server = RealtimeAlertServer()
    asyncio.get_event_loop().run_until_complete(server.start())
