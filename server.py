import asyncio
import websockets
from websockets.asyncio.server import ServerConnection

from models import Envelope, ChatMessage
from datetime import datetime

class Gateway:

    def __init__(self) -> None:
        self.connections: set[ServerConnection] = set()
        self.users: dict[str, ServerConnection] = dict()

    # Function to handle each client connection
    async def handle_client(self, connection: ServerConnection):
        # Add the new client to the set of connected clients
        self.connections.add(connection)
        try:
            # Listen for messages from the client
            async for message in connection:

                message = Envelope.model_validate_json(message)
                if message.data.type == "register":
                    self.users[message.data.name] = connection
                    continue

                # Broadcast the message to all other connected clients
                if message.data.to == "global":
                    for client in self.connections.copy():
                        if client != connection:
                            try:
                                await client.send(message.data.model_dump_json())
                            except websockets.exceptions.ConnectionClosed:
                                pass
                    continue
                
                send_client = self.users.get(message.data.to)
                if not send_client:
                    await connection.send(
                        ChatMessage(
                            from_="Mothership",
                            to="Sender Pod",
                            sent_at=datetime.now(),
                            message="Invalid user!"
                        ).model_dump_json()
                    )
                else:
                    try:
                        await send_client.send(message=message.data.model_dump_json())
                    except websockets.exceptions.ConnectionClosed:
                        pass

        except websockets.exceptions.ConnectionClosed:
            pass

        finally:
            # Remove the client from the set of connected clients
            self.connections.remove(connection)


# Main function to start the WebSocket server
async def main():
    gateway = Gateway()
    server = await websockets.serve(gateway.handle_client, 'localhost', 12345)
    await server.wait_closed()

# Run the server
if __name__ == "__main__":
    asyncio.run(main())