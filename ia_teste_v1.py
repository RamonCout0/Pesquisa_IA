import cv2
import mediapipe as mp
import numpy as np
import pyttsx3
import threading
import queue
import time
import math
import pythoncom
import random

# =============================================================================
# MÓDULO 1: SISTEMA DE VOZ (Blindado para Windows)
# =============================================================================
fila_fala = queue.Queue()

def worker_voz():
    pythoncom.CoInitialize()
    engine = pyttsx3.init()
    engine.setProperty('rate', 190)
    # Tenta voz feminina/PT-BR
    voices = engine.getProperty('voices')
    for v in voices:
        if "brazil" in v.name.lower() or "portugu" in v.name.lower():
            engine.setProperty('voice', v.id)
            break
            
    while True:
        txt = fila_fala.get()
        if txt is None: break
        try:
            engine.say(txt)
            engine.runAndWait()
        except: pass
        fila_fala.task_done()
    pythoncom.CoUninitialize()

thread_voz = threading.Thread(target=worker_voz, daemon=True)
thread_voz.start()

def falar(texto):
    # Só adiciona na fila se não estiver cheia (para não acumular delay)
    if fila_fala.qsize() < 2:
        fila_fala.put(texto)

# =============================================================================
# MÓDULO 2: VISUALIZAÇÃO (ROSTO PIXEL + CORPO CINEMÁTICO)
# =============================================================================
class RobotVisualizer:
    def __init__(self):
        # Configurações do Rosto Pixel
        self.emotion = "NEUTRO"
        self.blink_timer = time.time()
        self.is_blinking = False
        
        # Configurações do Corpo
        self.arm_left_angle = 10
        self.arm_right_angle = 10
        
    def draw_pixel_face(self):
        # Cria tela pequena 64x32
        canvas = np.zeros((32, 64, 3), dtype=np.uint8)
        c_x, c_y = 32, 16
        
        # Lógica de Piscar
        if time.time() - self.blink_timer > random.uniform(2, 5):
            self.is_blinking = True
            if time.time() - self.blink_timer > random.uniform(2, 5) + 0.15:
                self.is_blinking = False
                self.blink_timer = time.time()

        color = (255, 200, 0) # Azul
        if self.emotion == "BRAVO": color = (0, 0, 255) # Vermelho
        if self.emotion == "FELIZ": color = (0, 255, 255) # Amarelo
        
        # Olhos
        eye_l = (20, 16)
        eye_r = (44, 16)
        
        if self.is_blinking:
            cv2.line(canvas, (eye_l[0]-3, 16), (eye_l[0]+3, 16), color, 1)
            cv2.line(canvas, (eye_r[0]-3, 16), (eye_r[0]+3, 16), color, 1)
        elif self.emotion == "FELIZ":
            # Olhos ^ ^
            cv2.line(canvas, (eye_l[0]-2, 16), (eye_l[0], 14), color, 1)
            cv2.line(canvas, (eye_l[0], 14), (eye_l[0]+2, 16), color, 1)
            cv2.line(canvas, (eye_r[0]-2, 16), (eye_r[0], 14), color, 1)
            cv2.line(canvas, (eye_r[0], 14), (eye_r[0]+2, 16), color, 1)
        elif self.emotion == "BRAVO":
            # Olhos > <
            cv2.line(canvas, (eye_l[0]-2, 14), (eye_l[0]+2, 18), color, 1)
            cv2.line(canvas, (eye_r[0]-2, 18), (eye_r[0]+2, 14), color, 1)
        else: # Neutro
            cv2.rectangle(canvas, (eye_l[0]-2, 14), (eye_l[0]+2, 18), color, -1)
            cv2.rectangle(canvas, (eye_r[0]-2, 14), (eye_r[0]+2, 18), color, -1)

        # Upscale para visualização (Zoom 5x)
        return cv2.resize(canvas, (320, 160), interpolation=cv2.INTER_NEAREST)

    def draw_body(self, img_bg):
        # Desenha o corpo do robô na imagem de fundo
        h, w, _ = img_bg.shape
        cx, cy = w // 2, h - 100
        
        # Tronco
        cv2.rectangle(img_bg, (cx-40, cy-60), (cx+40, cy+40), (50, 50, 50), -1)
        cv2.rectangle(img_bg, (cx-40, cy-60), (cx+40, cy+40), (255, 255, 255), 2)
        
        # Função Cinemática (Calcula ponta do braço)
        def get_hand_pos(start, angle):
            rad = math.radians(angle)
            # Nota: -90 offset porque 0 graus no servo geralmente é lado, aqui ajustamos para baixo
            # Vamos simplificar: 0 = baixo, 180 = cima
            x = int(start[0] + 60 * math.sin(rad)) # 60 é o tamanho do braço
            y = int(start[1] + 60 * math.cos(rad) * -1) # Y inverte pra cima
            return (x, y)

        # Braço Esquerdo (Espelho do Usuário Direito)
        shoulder_l = (cx - 40, cy - 40)
        hand_l = get_hand_pos(shoulder_l, self.arm_left_angle)
        cv2.line(img_bg, shoulder_l, hand_l, (200, 200, 200), 8)
        cv2.circle(img_bg, hand_l, 10, (0, 0, 255), -1)
        
        # Braço Direito
        shoulder_r = (cx + 40, cy - 40)
        hand_r = get_hand_pos(shoulder_r, self.arm_right_angle)
        cv2.line(img_bg, shoulder_r, hand_r, (200, 200, 200), 8)
        cv2.circle(img_bg, hand_r, 10, (0, 0, 255), -1)

        return img_bg

# =============================================================================
# MÓDULO 3: VISÃO E INTEGRAÇÃO (MAIN LOOP)
# =============================================================================
cap = cv2.VideoCapture(0)
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

robot = RobotVisualizer()
falar("Sistema Mestre Iniciado. Me mostre seus movimentos.")

last_emotion = "NEUTRO"
emotion_cooldown = 0

print("🟢 INICIADO! Levante as mãos para mover o robô.")

while True:
    success, img = cap.read()
    if not success: break
    
    img = cv2.flip(img, 1) # Espelho
    h_cam, w_cam, _ = img.shape
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    
    # Reset padrão do robô (braços baixos se não ver ninguém)
    target_arm_l = 10
    target_arm_r = 10
    detected_fingers = 0
    
    if results.multi_hand_landmarks:
        for hand_lms, hand_info in zip(results.multi_hand_landmarks, results.multi_handedness):
            mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)
            
            # 1. MAPEAMENTO DE MOVIMENTO (CINEMÁTICA)
            # Pega altura do pulso (y: 0=topo, 1=base)
            wrist_y = hand_lms.landmark[0].y 
            
            # Converte Y (0.0 a 1.0) para Angulo (180 a 0)
            # Se wrist_y for 1.0 (baixo), angulo 0. Se 0.0 (alto), angulo 180.
            angle = int((1.0 - wrist_y) * 180)
            angle = max(0, min(180, angle)) # Trava limites
            
            # Descobre qual mão é (Esquerda ou Direita na tela)
            lbl = hand_info.classification[0].label
            if lbl == "Right": # Mão Direita do Usuário -> Braço Esquerdo do Robô
                target_arm_l = angle
            else:
                target_arm_r = angle
                
            # 2. CONTAGEM DE DEDOS (GESTOS)
            fingers = []
            tip_ids = [4, 8, 12, 16, 20]
            # Dedão (Lógica simplificada X)
            if hand_lms.landmark[4].x < hand_lms.landmark[3].x: fingers.append(1) # Dedão Dir
            else: fingers.append(0)
            # Outros
            for id in range(1, 5):
                if hand_lms.landmark[tip_ids[id]].y < hand_lms.landmark[tip_ids[id]-2].y:
                    fingers.append(1)
                else: fingers.append(0)
            detected_fingers = fingers.count(1)

    # Suavização do Movimento (Para o braço não tremer)
    robot.arm_left_angle += (target_arm_l - robot.arm_left_angle) * 0.2
    robot.arm_right_angle += (target_arm_r - robot.arm_right_angle) * 0.2

    # Lógica de Emoção baseada em gestos
    new_emotion = "NEUTRO"
    if detected_fingers == 2: new_emotion = "FELIZ"
    elif detected_fingers == 0 and results.multi_hand_landmarks: new_emotion = "BRAVO" # Punho
    elif detected_fingers == 5: new_emotion = "SURPRESA"
    
    # Atualiza emoção com cooldown (para não bugar a fala)
    if new_emotion != robot.emotion and time.time() > emotion_cooldown:
        robot.emotion = new_emotion
        emotion_cooldown = time.time() + 2.5 # Espera 2.5s para mudar de novo
        
        if new_emotion == "FELIZ": falar("Oba! Paz e amor.")
        if new_emotion == "BRAVO": falar("Ei! Por que você está bravo?")
        if new_emotion == "SURPRESA": falar("Oi! Tchau tchau!")

    # --- MONTAGEM DA TELA (INTERFACE) ---
    # 1. Pega o Rosto
    face_img = robot.draw_pixel_face()
    
    # 2. Cria área do Corpo
    body_img = np.zeros((320, 320, 3), dtype=np.uint8)
    body_img = robot.draw_body(body_img)
    
    # 3. Combina Rosto e Corpo (Lado Direito)
    # Empilha verticalmente
    robot_panel = np.vstack([face_img, body_img]) # 320 largura x (160+320) altura
    
    # 4. Redimensiona Câmera para caber na altura (480px)
    h_panel, w_panel, _ = robot_panel.shape
    cam_resized = cv2.resize(img, (int(w_cam * h_panel / h_cam), h_panel))
    
    # 5. Junta tudo lado a lado (Câmera + Robô)
    final_frame = np.hstack([cam_resized, robot_panel])
    
    cv2.imshow("ChibiBot - Digital Twin", final_frame)
    if cv2.waitKey(1) & 0xFF == 27: break

cap.release()
cv2.destroyAllWindows()