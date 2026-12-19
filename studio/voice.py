import asyncio, edge_tts, json, sys
async def speak(i,line):
    t=edge_tts.Communicate(line,'tr-TR-EmelNeural',rate='-4%',boundary='WordBoundary')
    with open(f'{i}.mp3','wb') as f:
        async for part in t.stream():
            if part['type']=='audio': f.write(part['data'])
for i,row in enumerate(json.load(open('studio/story.json'))[:int(sys.argv[1])]):
    asyncio.run(speak(i,row[-1]))
