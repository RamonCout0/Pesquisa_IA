import cv2
import numpy as np
import math
import time

class RobotBody:
    def __init__(self):
        self.width = 640
        self.height = 480
        
        # --- ESTADO DOS MOTORES (Angulos em Graus 0-180) ---
        # 90 é a posição neutra (braços para baixo, cabeça no centro)
        self.servo_head = 90
        self.servo_arm_L = 10  # Braço esquerdo (perto do corpo)
        self.servo_arm_R = 170 # Braço direito (perto do corpo - espelhado)
        
        # Dimensões do Robô (em pixels)
        self.center_x = self.width // 2
        self.center_y = 250
        self.body_w = 100
        self.body_h = 120
        self.arm_len = 90

    def get_joint_position(self, start_point, angle_deg, length):
        """
        Matemática Pura: Calcula onde a ponta do braço fica
        baseado no ângulo do motor.
        """
        # Converte graus para radianos (computador só entende radianos)
        angle_rad = math.radians(angle_deg)
        
        # Fórmula Mágica da Robótica (Cinemática Direta)
        # Lembre que no OpenCV o Y cresce para baixo, por isso o sinal de menos/mais
        end_x = int(start_point[0] + length * math.cos(angle_rad))
        end_y = int(start_point[1] - length * math.sin(angle_rad))
        
        return (end_x, end_y)

    def update(self):
        # Tela Cinza Escuro (Fundo)
        img = np.zeros((self.height, self.width, 3), dtype=np.uint8) + 30
        
        # 1. Desenha o CORPO (Retângulo Azul)
        top_left = (self.center_x - self.body_w//2, self.center_y - self.body_h//2)
        bottom_right = (self.center_x + self.body_w//2, self.center_y + self.body_h//2)
        cv2.rectangle(img, top_left, bottom_right, (200, 150, 0), -1) # Azul Cyan
        cv2.rectangle(img, top_left, bottom_right, (255, 255, 255), 2) # Borda Branca
        cv2.putText(img, "CHIBI-BOT", (self.center_x - 40, self.center_y + 10), cv2.FONT_HERSHEY_PLAIN, 1, (255,255,255), 1)

        # 2. Desenha a CABEÇA (Gira conforme o servo)
        # A cabeça é um retângulo que se desloca levemente para dar ilusão de giro 3D
        head_shift = (self.servo_head - 90) // 2 # Deslocamento visual
        head_center = (self.center_x + head_shift, self.center_y - self.body_h//2 - 60)
        
        cv2.rectangle(img, (head_center[0]-50, head_center[1]-50), (head_center[0]+50, head_center[1]+50), (200, 150, 0), -1)
        cv2.rectangle(img, (head_center[0]-50, head_center[1]-50), (head_center[0]+50, head_center[1]+50), (255, 255, 255), 2)
        
        # Olhos (Simples, só pra ter referência)
        cv2.circle(img, (head_center[0]-20, head_center[1]-10), 10, (0,0,0), -1)
        cv2.circle(img, (head_center[0]+20, head_center[1]-10), 10, (0,0,0), -1)

        # 3. Desenha BRAÇO ESQUERDO (Calculado com Trigonometria)
        shoulder_L = (self.center_x - self.body_w//2, self.center_y - self.body_h//3)
        # O servo Sg90 0º é geralmente para a direita, 90º meio, 180º esquerda.
        # Ajustamos o angulo para parecer natural na tela
        hand_L = self.get_joint_position(shoulder_L, self.servo_arm_L, self.arm_len)
        
        cv2.line(img, shoulder_L, hand_L, (255, 255, 255), 8) # Braço
        cv2.circle(img, hand_L, 15, (0, 0, 255), -1) # Mão Vermelha

        # 4. Desenha BRAÇO DIREITO
        shoulder_R = (self.center_x + self.body_w//2, self.center_y - self.body_h//3)
        hand_R = self.get_joint_position(shoulder_R, self.servo_arm_R, self.arm_len)
        
        cv2.line(img, shoulder_R, hand_R, (255, 255, 255), 8)
        cv2.circle(img, hand_R, 15, (0, 0, 255), -1)

        # HUD (Informações na tela)
        cv2.putText(img, f"CABECA: {self.servo_head} graus", (20, 30), cv2.FONT_HERSHEY_PLAIN, 1, (255,255,255))
        cv2.putText(img, f"BRACO E: {self.servo_arm_L} graus (Teclas A/D)", (20, 50), cv2.FONT_HERSHEY_PLAIN, 1, (255,255,255))
        cv2.putText(img, f"BRACO D: {self.servo_arm_R} graus (Teclas J/L)", (20, 70), cv2.FONT_HERSHEY_PLAIN, 1, (255,255,255))

        return img

    def tchauzinho(self):
        """Script de animação automática"""
        for _ in range(3):
            self.servo_arm_R = 120
            cv2.imshow("Simulador Fisico", self.update())
            cv2.waitKey(150)
            self.servo_arm_R = 160
            cv2.imshow("Simulador Fisico", self.update())
            cv2.waitKey(150)

# --- LOOP PRINCIPAL ---
bot = RobotBody()
print("🔧 Simulador de Corpo Iniciado")
print("Controles: Setas (Cabeça), A/D (Braço Esq), J/L (Braço Dir), T (Tchau)")

while True:
    frame = bot.update()
    cv2.imshow("Simulador Fisico", frame)
    
    key = cv2.waitKey(10) & 0xFF
    if key == 27: break # ESC
    
    # Controle Cabeça
    elif key == 81: bot.servo_head = max(0, bot.servo_head - 5) # Seta Esq
    elif key == 83: bot.servo_head = min(180, bot.servo_head + 5) # Seta Dir
    
    # Controle Braço Esquerdo
    elif key == ord('a'): bot.servo_arm_L = min(180, bot.servo_arm_L + 5)
    elif key == ord('d'): bot.servo_arm_L = max(0, bot.servo_arm_L - 5)
    
    # Controle Braço Direito
    elif key == ord('j'): bot.servo_arm_R = min(180, bot.servo_arm_R + 5)
    elif key == ord('l'): bot.servo_arm_R = max(0, bot.servo_arm_R - 5)
    
    # Script Automático
    elif key == ord('t'): bot.tchauzinho()

cv2.destroyAllWindows()