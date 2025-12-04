import cv2
import mediapipe as mp
import pyttsx3
import threading
import time
import queue
import pythoncom  # <--- NOVA BIBLIOTECA NECESSÁRIA

# --- 1. CONFIGURAÇÃO DA FILA DE VOZ (Blindada para Windows) ---
fila_fala = queue.Queue()

def trabalhador_da_voz():
    """
    Função que roda em segundo plano para gerenciar a fala
    """
    # [CORREÇÃO] Inicializa o sistema de som do Windows dentro da thread
    pythoncom.CoInitialize() 
    
    # Inicializa o motor de voz
    engine = pyttsx3.init()
    engine.setProperty('rate', 180) # Velocidade da fala
    
    # Tenta selecionar uma voz em português (opcional, tenta a primeira disponível)
    voices = engine.getProperty('voices')
    for voice in voices:
        if "brazil" in voice.name.lower() or "portugu" in voice.name.lower():
            engine.setProperty('voice', voice.id)
            break
            
    print("🔊 Sistema de áudio pronto e aguardando...")

    while True:
        try:
            texto = fila_fala.get()
            if texto is None: break
            
            print(f"🔈 Tentando falar: {texto}")
            engine.say(texto)
            engine.runAndWait()
            
            fila_fala.task_done()
        except Exception as e:
            print(f"❌ Erro crítico no áudio: {e}")
            
    pythoncom.CoUninitialize() # Fecha o sistema ao sair

# Inicia a thread
thread_voz = threading.Thread(target=trabalhador_da_voz, daemon=True)
thread_voz.start()

def falar_sem_travar(texto):
    fila_fala.put(texto)

# --- 2. CONFIGURAÇÃO DA VISÃO ---
cap = cv2.VideoCapture(0)
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils
tip_ids = [4, 8, 12, 16, 20]

# --- 3. LOOP PRINCIPAL ---
tempo_ultimo_fala = 0
COOLDOWN = 4 

print("🤖 Robô V3 Iniciado! (Com correção de driver de som)")
falar_sem_travar("Teste de áudio. Um, dois, três.")

try:
    while True:
        success, img = cap.read()
        if not success: break
        
        img = cv2.flip(img, 1)
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = hands.process(img_rgb)
        lm_list = []
        
        if results.multi_hand_landmarks:
            for hand_lms in results.multi_hand_landmarks:
                mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)
                for id, lm in enumerate(hand_lms.landmark):
                    h, w, c = img.shape
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    lm_list.append([id, cx, cy])

        if len(lm_list) != 0:
            fingers = []
            # Dedão
            if lm_list[tip_ids[0]][1] > lm_list[tip_ids[0] - 1][1]: fingers.append(1)
            else: fingers.append(0)
            # Outros dedos
            for id in range(1, 5):
                if lm_list[tip_ids[id]][2] < lm_list[tip_ids[id] - 2][2]: fingers.append(1)
                else: fingers.append(0)

            total_fingers = fingers.count(1)
            
            # Lógica de Falar
            agora = time.time()
            if (agora - tempo_ultimo_fala) > COOLDOWN:
                mensagem_tela = ""
                
                if total_fingers == 2:
                    mensagem_tela = "Paz e Amor"
                    falar_sem_travar("Paz e amor!")
                    tempo_ultimo_fala = agora
                    
                elif total_fingers == 5:
                    mensagem_tela = "Tchau"
                    falar_sem_travar("Até mais, humano.")
                    tempo_ultimo_fala = agora
                
                elif total_fingers == 0:
                    mensagem_tela = "Soco"
                    falar_sem_travar("Não brigue comigo.")
                    tempo_ultimo_fala = agora

                if mensagem_tela:
                    cv2.putText(img, mensagem_tela, (30, 60), cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 2)

        cv2.imshow("Robo V3", img)
        if cv2.waitKey(1) & 0xFF == 27: break

except KeyboardInterrupt:
    print("Encerrando...")
finally:
    cap.release()
    cv2.destroyAllWindows()