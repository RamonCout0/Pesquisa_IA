import pyttsx3

engine = pyttsx3.init()
voices = engine.getProperty('voices')

# Procura a voz ZIRA (Padrão Windows em Inglês/US, mas lê PT-BR com sotaque robótico engraçado)
# Ou procure a "Maria" se tiver o pacote PT-BR instalado no Windows
for v in voices:
    print(v.id) # Veja quais você tem
    if "Zira" in v.name or "Maria" in v.name:
        engine.setProperty('voice', v.id)

# TRUQUE: Velocidade absurda
engine.setProperty('rate', 250) 
engine.say("Oi humano. Eu sou um robô de verdade.")
engine.runAndWait()