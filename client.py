import asyncio
import websockets
from websockets.asyncio.client import ClientConnection
from models import Envelope, ChatMessage, Register

from datetime import datetime


class User:

    def __init__(self, name: str) -> None:
        self.name = name

    async def register(self, connection: ClientConnection):
        await connection.send(
            Envelope(
                data=Register(name=self.name)
            ).model_dump_json()
        )


    async def send_messages(self, connection: ClientConnection):
        while True:
            message = await asyncio.to_thread(input, "Message: ")
            to = await asyncio.to_thread(input, "To: ")
            await connection.send(
                Envelope(
                    data=ChatMessage(
                         from_=self.name, sent_at=datetime.now(), message=message, to=to
                    )
                ).model_dump_json()
            )
            
    async def receive_messages(self, connection: ClientConnection):
        async for message in connection:
            received = ChatMessage.model_validate_json(message)
            print(f"\r\nFrom: {received.from_}\nSent: {received.sent_at}\nMessage:\n\n{received.message}\n\r")

async def main():
    name = await asyncio.to_thread(input, "What is your name? ")
    user = User(name)
    async with websockets.connect('ws://localhost:12345') as websocket:
        await user.register(websocket)
        await asyncio.gather(
            user.send_messages(websocket),
            user.receive_messages(websocket)
        )

# Run the client
if __name__ == "__main__":
    asyncio.run(main())