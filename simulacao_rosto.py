import cv2
import numpy as np
import time
import random

class RobotFace:
    def __init__(self):
        # Tamanho da janela (Simulando uma tela de Raspberry Pi ou PC)
        self.width = 640
        self.height = 480
        # Estado atual da emoção
        self.emotion = "NEUTRO"
        
        # Cores (B, G, R) - Lembre que OpenCV usa BGR, não RGB
        self.COLOR_EYES = (255, 200, 0) # Azul Ciano (estilo Sci-Fi)
        self.COLOR_BG = (0, 0, 0)       # Preto (fundo OLED)
        
        # Variáveis para piscar
        self.last_blink = time.time()
        self.blink_interval = random.uniform(2, 4) # Pisca a cada 2 a 4 segundos
        self.is_blinking = False

    def draw_eye(self, img, center, size, type="open"):
        """Desenha um olho baseado no tipo (aberto, fechado, bravo)"""
        x, y = center
        w, h = size
        
        if type == "open":
            # Olho normal (Elipse cheia)
            cv2.ellipse(img, center, (w, h), 0, 0, 360, self.COLOR_EYES, -1)
            # Brilho no olho (para ficar fofo/chibi)
            cv2.circle(img, (x + int(w*0.3), y - int(h*0.3)), int(w*0.25), (255, 255, 255), -1)
            
        elif type == "closed":
            # Olho fechado (Linha reta)
            cv2.line(img, (x - w, y), (x + w, y), self.COLOR_EYES, 15)
            
        elif type == "happy":
            # Olho feliz (Arco para cima ^ )
            # O OpenCV desenha arcos como partes de elipses
            cv2.ellipse(img, (x, y + h//2), (w, h), 0, 180, 360, self.COLOR_EYES, 10)

        elif type == "sad":
            # Olho triste (Arco para baixo)
            cv2.ellipse(img, (x, y + h), (w, h), 0, 0, 180, self.COLOR_EYES, 10)
            
        elif type == "angry":
            # Olho bravo (Corte diagonal)
            # Desenha o olho normal primeiro
            cv2.ellipse(img, center, (w, h), 0, 0, 360, self.COLOR_EYES, -1)
            # Desenha uma "pálpebra" preta inclinada por cima
            pts = np.array([[x-w, y-h], [x+w, y], [x+w, y-h*2]], np.int32)
            cv2.fillPoly(img, [pts], self.COLOR_BG)

    def update(self):
        # 1. Cria o fundo preto (Limpa a tela a cada frame)
        img = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        
        # 2. Gerencia o Piscar (Automático)
        now = time.time()
        if now - self.last_blink > self.blink_interval:
            self.is_blinking = True
            if now - self.last_blink > self.blink_interval + 0.15: # Pisca rápido (0.15s)
                self.is_blinking = False
                self.last_blink = now
                self.blink_interval = random.uniform(2, 5) # Define próximo tempo aleatório

        # 3. Define como desenhar baseado na Emoção
        eye_type = "open"
        mouth_type = "neutral"
        
        if self.is_blinking:
            eye_type = "closed"
        elif self.emotion == "FELIZ":
            eye_type = "happy"
        elif self.emotion == "TRISTE":
            eye_type = "sad"
        elif self.emotion == "BRAVO":
            eye_type = "angry"
        
        # 4. Desenha os Olhos
        center_y = self.height // 2
        center_x = self.width // 2
        eye_offset_x = 120  # Distância do centro
        eye_size = (60, 80) # Largura, Altura do olho

        # Olho Esquerdo
        self.draw_eye(img, (center_x - eye_offset_x, center_y), eye_size, eye_type)
        # Olho Direito
        self.draw_eye(img, (center_x + eye_offset_x, center_y), eye_size, eye_type)

        # 5. Escreve o estado na tela (Debug)
        cv2.putText(img, f"MODO: {self.emotion} (Tecle 1-4)", (20, 40), cv2.FONT_HERSHEY_PLAIN, 1.5, (100, 100, 100), 1)
        
        return img

# --- LOOP PRINCIPAL ---
face = RobotFace()

print("🖥️ Display do Robô Iniciado")
print("TECLAS: 1=Neutro, 2=Feliz, 3=Triste, 4=Bravo, ESC=Sair")

while True:
    frame = face.update()
    
    cv2.imshow("Display ChibiBot", frame)
    
    key = cv2.waitKey(16) & 0xFF # Espera 16ms (aprox 60 FPS)
    
    if key == 27: # ESC
        break
    elif key == ord('1'):
        face.emotion = "NEUTRO"
    elif key == ord('2'):
        face.emotion = "FELIZ"
    elif key == ord('3'):
        face.emotion = "TRISTE"
    elif key == ord('4'):
        face.emotion = "BRAVO"

cv2.destroyAllWindows()