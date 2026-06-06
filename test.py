import asyncio
import edge_tts

async def main():
    communicate = edge_tts.Communicate(
        "నమస్కారం. ఇది టెస్ట్ ఆడియో.",
        voice="te-IN-ShrutiNeural"
    )

    await communicate.save("test.mp3")

asyncio.run(main())