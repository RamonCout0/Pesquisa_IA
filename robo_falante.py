import cv2
import mediapipe as mp
import pyttsx3
import threading
import time

# --- 1. CONFIGURAÇÃO DA VOZ ---
engine = pyttsx3.init()
# Configura para uma velocidade mais natural
engine.setProperty('rate', 180) 

# Função para falar sem travar o vídeo (O Pulo do Gato!)
def falar_assincrono(texto):
    def _falar():
        engine.say(texto)
        engine.runAndWait()
    
    # Cria um "funcionário" separado só para falar isso
    thread_voz = threading.Thread(target=_falar)
    thread_voz.start()

# --- 2. CONFIGURAÇÃO DA VISÃO ---
cap = cv2.VideoCapture(0)
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils
tip_ids = [4, 8, 12, 16, 20]

# --- 3. VARIÁVEIS DE CONTROLE ---
ultimo_gesto = ""
tempo_ultimo_fala = 0
COOLDOWN = 3 # Segundos que ela espera para falar de novo (para não ficar repetindo)

print("🤖 Robô Iniciado! Faça gestos para a câmera...")
falar_assincrono("Olá! Estou pronta para ver seus gestos.")

while True:
    success, img = cap.read()
    if not success: break
    
    # Prepara a imagem
    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    
    lm_list = []
    
    # Se detectou mão
    if results.multi_hand_landmarks:
        for hand_lms in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)
            
            for id, lm in enumerate(hand_lms.landmark):
                h, w, c = img.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([id, cx, cy])

    # Lógica de Contar Dedos
    if len(lm_list) != 0:
        fingers = []

        # Dedão (Lógica lateral)
        if lm_list[tip_ids[0]][1] > lm_list[tip_ids[0] - 1][1]:
            fingers.append(1)
        else:
            fingers.append(0)

        # Outros 4 dedos (Lógica vertical)
        for id in range(1, 5):
            if lm_list[tip_ids[id]][2] < lm_list[tip_ids[id] - 2][2]:
                fingers.append(1)
            else:
                fingers.append(0)

        total_fingers = fingers.count(1)
        mensagem_tela = f"Dedos: {total_fingers}"
        
        # --- 4. CÉREBRO: DECIDE O QUE FALAR ---
        # Só fala se passou 3 segundos desde a última fala
        agora = time.time()
        if (agora - tempo_ultimo_fala) > COOLDOWN:
            
            if total_fingers == 2:
                mensagem_tela = "GESTO: Paz e Amor"
                falar_assincrono("Paz e amor, humano!")
                tempo_ultimo_fala = agora # Reseta o relógio
                
            elif total_fingers == 5:
                mensagem_tela = "GESTO: Pare / Tchau"
                falar_assincrono("Tchau tchau! Até logo.")
                tempo_ultimo_fala = agora
            
            elif total_fingers == 0:
                mensagem_tela = "GESTO: Soco"
                falar_assincrono("Ei! Sem violência por favor.")
                tempo_ultimo_fala = agora

        # Escreve na tela o que está acontecendo
        cv2.rectangle(img, (20, 20), (500, 80), (0, 0, 0), cv2.FILLED)
        cv2.putText(img, mensagem_tela, (30, 60), cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 2)

    cv2.imshow("Visão + Voz Integrada", img)
    if cv2.waitKey(1) & 0xFF == 27: # ESC para sair
        break

cap.release()
cv2.destroyAllWindows()