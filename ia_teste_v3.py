import cv2
import mediapipe as mp
import numpy as np
import threading
import queue
import time
import math
import random
import io
from gtts import gTTS
import pygame

# =============================================================================
# MÓDULO 1: VOZ (Igual ao anterior)
# =============================================================================
pygame.mixer.init()
fila_fala = queue.Queue()

def worker_voz():
    while True:
        txt = fila_fala.get()
        if txt is None: break
        try:
            # print(f"🔊 Falando: {txt}") # Descomente para debug
            tts = gTTS(text=txt, lang='pt')
            fp = io.BytesIO()
            tts.write_to_fp(fp)
            fp.seek(0)
            pygame.mixer.music.load(fp)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
        except Exception: pass
        fila_fala.task_done()

thread_voz = threading.Thread(target=worker_voz, daemon=True)
thread_voz.start()

def falar(texto):
    if fila_fala.qsize() < 1: # Fila menor para resposta mais rápida
        fila_fala.put(texto)

# =============================================================================
# MÓDULO 2: VISUALIZAÇÃO (ROBÔ)
# =============================================================================
class RobotVisualizer:
    def __init__(self):
        self.emotion = "NEUTRO"
        self.blink_timer = time.time()
        self.is_blinking = False
        self.arm_left_angle = 10
        self.arm_right_angle = 10
        
    def draw_pixel_face(self):
        canvas = np.zeros((32, 64, 3), dtype=np.uint8)
        
        if time.time() - self.blink_timer > random.uniform(2, 5):
            self.is_blinking = True
            if time.time() - self.blink_timer > random.uniform(2, 5) + 0.15:
                self.is_blinking = False
                self.blink_timer = time.time()

        color = (255, 200, 0)
        if self.emotion == "BRAVO": color = (0, 0, 255)
        if self.emotion == "FELIZ": color = (0, 255, 255)
        if self.emotion == "SURPRESA": color = (255, 0, 255)
        
        eye_l, eye_r = (20, 16), (44, 16)
        
        if self.is_blinking:
            cv2.line(canvas, (eye_l[0]-3, 16), (eye_l[0]+3, 16), color, 1)
            cv2.line(canvas, (eye_r[0]-3, 16), (eye_r[0]+3, 16), color, 1)
        elif self.emotion == "FELIZ":
            cv2.line(canvas, (eye_l[0]-2, 16), (eye_l[0], 14), color, 1)
            cv2.line(canvas, (eye_l[0], 14), (eye_l[0]+2, 16), color, 1)
            cv2.line(canvas, (eye_r[0]-2, 16), (eye_r[0], 14), color, 1)
            cv2.line(canvas, (eye_r[0], 14), (eye_r[0]+2, 16), color, 1)
        elif self.emotion == "BRAVO":
            cv2.line(canvas, (eye_l[0]-2, 14), (eye_l[0]+2, 18), color, 1)
            cv2.line(canvas, (eye_r[0]-2, 18), (eye_r[0]+2, 14), color, 1)
        elif self.emotion == "SURPRESA":
            cv2.rectangle(canvas, (eye_l[0]-2, 14), (eye_l[0]+2, 18), color, 1)
            cv2.rectangle(canvas, (eye_r[0]-2, 14), (eye_r[0]+2, 18), color, 1)
        else: # Neutro
            cv2.rectangle(canvas, (eye_l[0]-2, 14), (eye_l[0]+2, 18), color, -1)
            cv2.rectangle(canvas, (eye_r[0]-2, 14), (eye_r[0]+2, 18), color, -1)

        return cv2.resize(canvas, (320, 160), interpolation=cv2.INTER_NEAREST)

    def draw_body(self, img_bg):
        h, w, _ = img_bg.shape
        cx, cy = w // 2, h - 100
        
        cv2.rectangle(img_bg, (cx-40, cy-60), (cx+40, cy+40), (50, 50, 50), -1)
        cv2.rectangle(img_bg, (cx-40, cy-60), (cx+40, cy+40), (255, 255, 255), 2)
        
        def get_hand_pos(start, angle):
            rad = math.radians(angle)
            x = int(start[0] + 60 * math.sin(rad))
            y = int(start[1] + 60 * math.cos(rad) * -1)
            return (x, y)

        shoulder_l = (cx - 40, cy - 40)
        hand_l = get_hand_pos(shoulder_l, self.arm_left_angle)
        cv2.line(img_bg, shoulder_l, hand_l, (200, 200, 200), 8)
        cv2.circle(img_bg, hand_l, 10, (0, 0, 255), -1)
        
        shoulder_r = (cx + 40, cy - 40)
        hand_r = get_hand_pos(shoulder_r, self.arm_right_angle)
        cv2.line(img_bg, shoulder_r, hand_r, (200, 200, 200), 8)
        cv2.circle(img_bg, hand_r, 10, (0, 0, 255), -1)
        return img_bg

# =============================================================================
# MÓDULO 3: LOOP PRINCIPAL (CALIBRADO)
# =============================================================================
cap = cv2.VideoCapture(0)
mp_hands = mp.solutions.hands
# Aumentei a confiança para evitar mão piscando
hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.7, min_tracking_confidence=0.7) 
mp_draw = mp.solutions.drawing_utils

robot = RobotVisualizer()
falar("Calibragem pronta.")

emotion_cooldown = 0
prev_fingers = -1

while True:
    success, img = cap.read()
    if not success: break
    
    img = cv2.flip(img, 1)
    h_cam, w_cam, _ = img.shape
    
    # --- DESENHO DA ZONA DE CONTROLE (Visual Debug) ---
    # Imagine uma caixa no centro da tela. Só mova a mão aqui dentro!
    # Topo: 20% da tela, Fundo: 80% da tela
    y_min, y_max = int(h_cam * 0.2), int(h_cam * 0.8)
    cv2.rectangle(img, (50, y_min), (w_cam-50, y_max), (0, 255, 0), 1)
    cv2.putText(img, "Mova a mao DENTRO do quadrado", (60, y_min - 10), cv2.FONT_HERSHEY_PLAIN, 1, (0, 255, 0), 1)

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    
    target_arm_l = 10
    target_arm_r = 10
    detected_fingers = 0
    
    if results.multi_hand_landmarks:
        for hand_lms, hand_info in zip(results.multi_hand_landmarks, results.multi_handedness):
            mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)
            
            # --- MELHORIA 1: INTERPOLAÇÃO (MATH FIX) ---
            wrist_y = hand_lms.landmark[0].y # Pega a altura do pulso (0.0 a 1.0)
            
            # Converte a posição do pulso para pixels
            wrist_px = int(wrist_y * h_cam)
            
            # A Mágica: Mapeia o intervalo [y_min, y_max] para [180, 0] graus
            # np.interp(valor_atual, [min_entrada, max_entrada], [min_saida, max_saida])
            angle = np.interp(wrist_px, [y_min, y_max], [170, 10]) # 170=Cima, 10=Baixo
            
            # Define qual braço mexer
            lbl = hand_info.classification[0].label
            if lbl == "Right": target_arm_l = angle # Espelho
            else: target_arm_r = angle
            
            # Contagem de Dedos
            fingers = []
            tip_ids = [4, 8, 12, 16, 20]
            # Dedão
            if hand_lms.landmark[4].x < hand_lms.landmark[3].x: fingers.append(1)
            else: fingers.append(0)
            # Outros
            for id in range(1, 5):
                if hand_lms.landmark[tip_ids[id]].y < hand_lms.landmark[tip_ids[id]-2].y:
                    fingers.append(1)
                else: fingers.append(0)
            
            # Só atualiza gestos se tiver certeza (evita disparar com ruído)
            current_fingers = fingers.count(1)
            if current_fingers == prev_fingers:
                detected_fingers = current_fingers
            prev_fingers = current_fingers

    # --- MELHORIA 2: SUAVIZAÇÃO MAIS RÁPIDA ---
    # Mudei de 0.2 para 0.3 (robô reage mais rápido)
    robot.arm_left_angle += (target_arm_l - robot.arm_left_angle) * 0.3
    robot.arm_right_angle += (target_arm_r - robot.arm_right_angle) * 0.3

    # Lógica de Emoção
    new_emotion = "NEUTRO"
    if detected_fingers == 2: new_emotion = "FELIZ"
    elif detected_fingers == 0 and results.multi_hand_landmarks: new_emotion = "BRAVO"
    elif detected_fingers == 5: new_emotion = "SURPRESA"
    
    if new_emotion != robot.emotion and time.time() > emotion_cooldown:
        robot.emotion = new_emotion
        emotion_cooldown = time.time() + 3.0
        
        if new_emotion == "FELIZ": falar("Paz e amor.")
        if new_emotion == "BRAVO": falar("Estou ficando brava!")
        if new_emotion == "SURPRESA": falar("Tchau tchau!")

    # Desenho da Interface
    face_img = robot.draw_pixel_face()
    body_img = np.zeros((320, 320, 3), dtype=np.uint8)
    body_img = robot.draw_body(body_img)
    robot_panel = np.vstack([face_img, body_img])
    
    h_panel, w_panel, _ = robot_panel.shape
    cam_resized = cv2.resize(img, (int(w_cam * h_panel / h_cam), h_panel))
    final_frame = np.hstack([cam_resized, robot_panel])
    
    cv2.imshow("ChibiBot V3 - Calibrada", final_frame)
    if cv2.waitKey(1) & 0xFF == 27: break

cap.release()
cv2.destroyAllWindows()