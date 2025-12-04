import asyncio
import edge_tts
import pygame
import os

pygame.mixer.init()

async def testar_voz(texto, nome_arquivo, config):
    print(f"Gerando: {config['desc']}")
    communicate = edge_tts.Communicate(texto, config['voz'], rate=config['rate'], pitch=config['pitch'])
    await communicate.save(nome_arquivo)
    
    pygame.mixer.music.load(nome_arquivo)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pass
    pygame.mixer.music.unload()

async def main():
    frase = "SOBROU NADA PARA O BETINHA KKKKKKKKKKKK"

    # 1. ESTILO ANIME / CRIANÇA (Francisca modificada)
    # Aumentamos muito o pitch para parecer criança
    await testar_voz(frase, "anime.mp3", {
        'voz': "pt-BR-FranciscaNeural",
        'rate': "+25%", 
        'pitch': "+90Hz", # O Pulo do Gato: Tom bem alto
        'desc': "Estilo Anime/Criança"
    })

    # 2. ESTILO ROBÔ RÁPIDO (Antonio modificado)
    # Rápido e agudo, parece robô de filme scifi
    await testar_voz(frase, "robo.mp3", {
        'voz': "pt-BR-AntonioNeural",
        'rate': "+40%",
        'pitch': "+50Hz",
        'desc': "Estilo Robô Scifi"
    })
    
    # 3. ESTILO YARIS (Voz diferente, às vezes disponível)
    # Tenta usar a voz da Yara (se disponível), que é mais leve
    try:
        await testar_voz(frase, "yara.mp3", {
            'voz': "pt-BR-YaraNeural",
            'rate': "+10%",
            'pitch': "+20Hz",
            'desc': "Estilo Yara (Alternativo)"
        })
    except:
        print("Voz Yara não disponível no servidor.")

if __name__ == "__main__":
    asyncio.run(main())