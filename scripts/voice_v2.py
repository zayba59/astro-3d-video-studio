import asyncio
from pathlib import Path
import edge_tts

TEXT = "Oğlak, bugün hedeflerine farklı bir açıdan bakabilirsin. Küçük ama düzenli adımlar, yeni fikirler için alan açabilir. Kendine zaman tanı ve çevrendeki insanları dikkatle dinle."

async def main():
    out = Path("voice-preview")
    out.mkdir(exist_ok=True)
    for voice in ("tr-TR-EmelNeural", "tr-TR-AhmetNeural"):
        speech = edge_tts.Communicate(TEXT, voice, rate="-5%", boundary="WordBoundary")
        subtitles = edge_tts.SubMaker()
        with (out / (voice + ".mp3")).open("wb") as f:
            async for chunk in speech.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    subtitles.feed(chunk)
        (out / (voice + ".srt")).write_text(subtitles.get_srt(), encoding="utf-8")

if __name__ == "__main__":
    asyncio.run(main())
