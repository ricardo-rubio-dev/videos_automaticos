import asyncio
import platform
import os

if platform.system() == "Windows":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

import edge_tts

async def test():
    voices_to_test = [
        "es-MX-JorgeNeural",
        "es-MX-DaliaNeural", 
        "es-ES-AlvaroNeural",
    ]
    
    for voice in voices_to_test:
        print(f"Probando {voice}...", end=" ")
        try:
            c = edge_tts.Communicate("Hola, bienvenidos al quiz. Esta es una prueba de voz.", voice)
            fname = f"test_{voice}.mp3"
            await c.save(fname)
            size = os.path.getsize(fname)
            print(f"OK ({size} bytes)")
        except Exception as e:
            print(f"FALLO: {e}")

asyncio.run(test())
