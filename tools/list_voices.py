import asyncio
import edge_tts

async def main():
    voices = await edge_tts.list_voices()
    en_males = [v for v in voices if v['Locale'].startswith('en-') and v['Gender'] == 'Male']
    for v in en_males[:20]:
        print(f"{v['ShortName']} | {v['Locale']} | FriendlyName: {v.get('FriendlyName', '')}")

if __name__ == '__main__':
    asyncio.run(main())

