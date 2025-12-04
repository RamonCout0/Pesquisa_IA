import cv2
import mediapipe as mp
import pyttsx3
import threading
import time
import queue # Importamos a biblioteca de Fila

# --- 1. CONFIGURAÇÃO DA FILA DE VOZ (A Correção) ---
# Criamos uma fila onde os textos vão esperar
fila_fala = queue.Queue()

def trabalhador_da_voz():
    """
    Esta função fica rodando eternamente em segundo plano.
    Ela verifica se tem algo na fila. Se tiver, ela fala.
    """
    # Inicializa o engine DENTRO da thread dedicada para evitar conflitos
    engine = pyttsx3.init()
    engine.setProperty('rate', 180) 
    
    while True:
        # Pega o próximo texto da fila (bloqueia até ter algo)
        texto = fila_fala.get()
        
        if texto is None: # Comando para parar
            break
            
        try:
            engine.say(texto)
            engine.runAndWait()
        except Exception as e:
            print(f"Erro na voz: {e}")
            
        fila_fala.task_done()

# Iniciamos a thread da voz APENAS UMA VEZ no começo
thread_voz = threading.Thread(target=trabalhador_da_voz, daemon=True)
thread_voz.start()

# Função simples para mandar texto para a fila
def falar_sem_travar(texto):
    fila_fala.put(texto)

# --- 2. CONFIGURAÇÃO DA VISÃO ---
cap = cv2.VideoCapture(0)
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils
tip_ids = [4, 8, 12, 16, 20]

# --- 3. VARIÁVEIS DE CONTROLE ---
tempo_ultimo_fala = 0
COOLDOWN = 4 # Aumentei um pouco para ela não falar em cima da própria fala

print("🤖 Robô Iniciado v2.0! (Correção de Voz)")
falar_sem_travar("Sistema corrigido. Estou pronta.")

try:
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
            agora = time.time()
            if (agora - tempo_ultimo_fala) > COOLDOWN:
                
                if total_fingers == 2:
                    mensagem_tela = "GESTO: Paz e Amor"
                    print("🗣️ Falando: Paz e Amor")
                    falar_sem_travar("Paz e amor, humano!")
                    tempo_ultimo_fala = agora
                    
                elif total_fingers == 5:
                    mensagem_tela = "GESTO: Pare / Tchau"
                    print("🗣️ Falando: Tchau")
                    falar_sem_travar("Tchau tchau! Até logo.")
                    tempo_ultimo_fala = agora
                
                elif total_fingers == 0:
                    mensagem_tela = "GESTO: Soco"
                    print("🗣️ Falando: Sem violência")
                    falar_sem_travar("Ei! Sem violência por favor.")
                    tempo_ultimo_fala = agora

            # Escreve na tela o que está acontecendo
            cv2.rectangle(img, (20, 20), (500, 80), (0, 0, 0), cv2.FILLED)
            cv2.putText(img, mensagem_tela, (30, 60), cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 2)

        cv2.imshow("Visão + Voz Integrada v2", img)
        if cv2.waitKey(1) & 0xFF == 27: # ESC para sair
            break

except KeyboardInterrupt:
    print("Encerrando...")
finally:
    cap.release()
    cv2.destroyAllWindows()