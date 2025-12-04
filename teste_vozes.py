import asyncio
import edge_tts
import pygame
import os

# Inicializa o mixer de som
pygame.mixer.init()

async def falar_com_estilo(texto, voz, velocidade, tom):
    arquivo_temp = "fala_temp.mp3"
    
    # Gera o áudio com parâmetros personalizados
    # rate: velocidade (+20% fica mais rápido/fofo)
    # pitch: tom (+50Hz fica mais agudo/criança)
    comunicate = edge_tts.Communicate(texto, voz, rate=velocidade, pitch=tom)
    await comunicate.save(arquivo_temp)
    
    # Toca o áudio
    print(f"🔊 Testando: {voz} | Vel: {velocidade} | Tom: {tom}")
    pygame.mixer.music.load(arquivo_temp)
    pygame.mixer.music.play()
    
    while pygame.mixer.music.get_busy():
        pass
        
    pygame.mixer.music.unload()
    os.remove(arquivo_temp)

async def main():
    print("--- TESTE DE VOZES CHIBI ---")
    
    frase = "O que sobra para o betinha? NADAAAA."
    
    # Opção 1: Francisca (Padrão BR) - Estilo Fofa
    await falar_com_estilo(frase, "pt-BR-FranciscaNeural", "+20%", "+30Hz")
    
    # Opção 2: Antonio (Padrão BR) - Estilo Robôzinho Menino
    await falar_com_estilo(frase, "pt-BR-AntonioNeural", "+25%", "+40Hz")
    
    # Opção 3: Thalita (Outra opção feminina)
    await falar_com_estilo(frase, "pt-BR-ThalitaNeural", "+10%", "+20Hz")

if __name__ == "__main__":
    asyncio.run(main())