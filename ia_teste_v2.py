import cv2
import mediapipe as mp
import numpy as np
import threading
import queue
import time
import math
import random
import os

# NOVAS BIBLIOTECAS DE VOZ
from gtts import gTTS
import pygame
import io

# =============================================================================
# MÓDULO 1: SISTEMA DE VOZ (GOOGLE TTS + PYGAME) - INFALÍVEL
# =============================================================================
# Inicializa o mixer de som
pygame.mixer.init()
fila_fala = queue.Queue()

def worker_voz():
    """
    Pega texto, manda pro Google, baixa o MP3 e toca.
    """
    while True:
        txt = fila_fala.get()
        if txt is None: break
        
        try:
            print(f"🔊 Gerando áudio: {txt}")
            # 1. Gera o áudio com o Google
            tts = gTTS(text=txt, lang='pt')
            
            # 2. Salva num arquivo temporário na memória (sem criar lixo no HD)
            fp = io.BytesIO()
            tts.write_to_fp(fp)
            fp.seek(0)
            
            # 3. Toca o áudio
            pygame.mixer.music.load(fp)
            pygame.mixer.music.play()
            
            # Espera terminar de falar
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
                
        except Exception as e:
            print(f"Erro ao falar: {e}")
            
        fila_fala.task_done()

thread_voz = threading.Thread(target=worker_voz, daemon=True)
thread_voz.start()

def falar(texto):
    if fila_fala.qsize() < 2: # Evita acumular muita fala
        fila_fala.put(texto)

# =============================================================================
# MÓDULO 2: VISUALIZAÇÃO (ROSTO PIXEL + CORPO)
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
        
        # Piscar
        if time.time() - self.blink_timer > random.uniform(2, 5):
            self.is_blinking = True
            if time.time() - self.blink_timer > random.uniform(2, 5) + 0.15:
                self.is_blinking = False
                self.blink_timer = time.time()

        color = (255, 200, 0)
        if self.emotion == "BRAVO": color = (0, 0, 255)
        if self.emotion == "FELIZ": color = (0, 255, 255)
        if self.emotion == "SURPRESA": color = (255, 0, 255) # Roxo
        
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
        
        # Tronco
        cv2.rectangle(img_bg, (cx-40, cy-60), (cx+40, cy+40), (50, 50, 50), -1)
        cv2.rectangle(img_bg, (cx-40, cy-60), (cx+40, cy+40), (255, 255, 255), 2)
        
        def get_hand_pos(start, angle):
            rad = math.radians(angle)
            x = int(start[0] + 60 * math.sin(rad))
            y = int(start[1] + 60 * math.cos(rad) * -1)
            return (x, y)

        # Braços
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
# MÓDULO 3: LOOP PRINCIPAL
# =============================================================================
cap = cv2.VideoCapture(0)
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

robot = RobotVisualizer()

print("🟢 INICIANDO... Aguarde a voz do Google.")
falar("Olá! Agora eu tenho a voz do Google.") # Teste inicial

last_emotion = "NEUTRO"
emotion_cooldown = 0

while True:
    success, img = cap.read()
    if not success: break
    
    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    
    target_arm_l = 10
    target_arm_r = 10
    detected_fingers = 0
    
    if results.multi_hand_landmarks:
        for hand_lms, hand_info in zip(results.multi_hand_landmarks, results.multi_handedness):
            mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)
            
            # Movimento do Braço
            wrist_y = hand_lms.landmark[0].y 
            angle = int((1.0 - wrist_y) * 180)
            angle = max(0, min(180, angle))
            
            if hand_info.classification[0].label == "Right": target_arm_l = angle
            else: target_arm_r = angle
            
            # Contagem de Dedos
            fingers = []
            tip_ids = [4, 8, 12, 16, 20]
            if hand_lms.landmark[4].x < hand_lms.landmark[3].x: fingers.append(1)
            else: fingers.append(0)
            for id in range(1, 5):
                if hand_lms.landmark[tip_ids[id]].y < hand_lms.landmark[tip_ids[id]-2].y:
                    fingers.append(1)
                else: fingers.append(0)
            detected_fingers = fingers.count(1)

    # Suavização
    robot.arm_left_angle += (target_arm_l - robot.arm_left_angle) * 0.2
    robot.arm_right_angle += (target_arm_r - robot.arm_right_angle) * 0.2

    # Lógica de Emoção
    new_emotion = "NEUTRO"
    if detected_fingers == 2: new_emotion = "FELIZ"
    elif detected_fingers == 0 and results.multi_hand_landmarks: new_emotion = "BRAVO"
    elif detected_fingers == 5: new_emotion = "SURPRESA"
    
    if new_emotion != robot.emotion and time.time() > emotion_cooldown:
        robot.emotion = new_emotion
        emotion_cooldown = time.time() + 3.0 # Aumentei o tempo pq gTTS demora um pouquinho mais
        
        if new_emotion == "FELIZ": falar("Que legal! Paz e amor.")
        if new_emotion == "BRAVO": falar("Estou ficando brava!")
        if new_emotion == "SURPRESA": falar("Tchau tchau humano!")

    # Desenho da Interface
    face_img = robot.draw_pixel_face()
    body_img = np.zeros((320, 320, 3), dtype=np.uint8)
    body_img = robot.draw_body(body_img)
    robot_panel = np.vstack([face_img, body_img])
    
    h_panel, w_panel, _ = robot_panel.shape
    h_cam, w_cam, _ = img.shape
    cam_resized = cv2.resize(img, (int(w_cam * h_panel / h_cam), h_panel))
    
    final_frame = np.hstack([cam_resized, robot_panel])
    
    cv2.imshow("ChibiBot - Com Voz Google", final_frame)
    if cv2.waitKey(1) & 0xFF == 27: break

cap.release()
cv2.destroyAllWindows()