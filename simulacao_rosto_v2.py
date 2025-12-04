import cv2
import numpy as np
import time
import random

class PixelFace:
    def __init__(self):
        # --- O SEGREDO DO PIXEL ART ---
        # Desenhamos numa tela minúscula (64x32)
        self.w_low = 64
        self.h_low = 32
        self.scale = 10 # Multiplica por 10 para ver no PC (vira 640x320)
        
        self.emotion = "NEUTRO"
        
        # Cores (Blue, Green, Red)
        self.COR_PIXEL = (255, 200, 0)   # Azul Ciano
        self.COR_FUNDO = (0, 0, 0)       # Preto
        self.COR_ROSA  = (180, 105, 255) # Rosa (para bochechas)
        self.COR_BRANCO = (255, 255, 255)

        # Controle de Piscar
        self.last_blink = time.time()
        self.blink_interval = random.uniform(2, 5)
        self.is_blinking = False

    def draw_heart(self, img, x, y):
        """Desenha um coração pixelado simples"""
        # Formato de coração em coordenadas relativas
        # Linha 1: . X . X .
        # Linha 2: X X X X X
        # Linha 3: X X X X X
        # Linha 4: . X X X .
        # Linha 5: . . X . .
        pontos = [
            (x-2, y-2), (x+2, y-2), # Topo
            (x-4, y-1), (x+4, y-1), # Lados
            (x, y+4)                # Ponta de baixo
        ]
        # Preenche um polígono (losango/coração tosco que fica fofo em pixel)
        pts = np.array([
            [x-2, y-2], [x+2, y-2], [x+4, y], [x, y+4], [x-4, y]
        ], np.int32)
        cv2.fillPoly(img, [pts], self.COR_ROSA) # Coração Rosa ou Azul? Pus Rosa pra destacar

    def update(self):
        # 1. Cria a tela PEQUENA (Low Res)
        canvas = np.zeros((self.h_low, self.w_low, 3), dtype=np.uint8)
        
        # Lógica de Piscar
        now = time.time()
        if now - self.last_blink > self.blink_interval:
            self.is_blinking = True
            if now - self.last_blink > self.blink_interval + 0.15:
                self.is_blinking = False
                self.last_blink = now
                self.blink_interval = random.uniform(2, 5)

        # Coordenadas dos olhos na tela pequena
        centro_y = self.h_low // 2
        centro_x = self.w_low // 2
        offset_x = 12 # Distância do centro
        
        olho_esq = (centro_x - offset_x, centro_y)
        olho_dir = (centro_x + offset_x, centro_y)

        # --- DESENHO DAS EXPRESSÕES ---
        
        if self.is_blinking:
            # Linha reta (Olho fechado)
            cv2.line(canvas, (olho_esq[0]-3, centro_y), (olho_esq[0]+3, centro_y), self.COR_PIXEL, 1)
            cv2.line(canvas, (olho_dir[0]-3, centro_y), (olho_dir[0]+3, centro_y), self.COR_PIXEL, 1)

        elif self.emotion == "APAIXONADA":
            # Desenha Corações
            self.draw_heart(canvas, olho_esq[0], olho_esq[1])
            self.draw_heart(canvas, olho_dir[0], olho_dir[1])
            # Bochechas coradas
            cv2.rectangle(canvas, (olho_esq[0]-5, centro_y+5), (olho_esq[0]-3, centro_y+6), self.COR_ROSA, -1)
            cv2.rectangle(canvas, (olho_dir[0]+3, centro_y+5), (olho_dir[0]+5, centro_y+6), self.COR_ROSA, -1)

        elif self.emotion == "FELIZ":
            # Arcos para cima ^ ^
            # Como é pixel art, desenhamos linhas manuais
            # Esq
            pts_e = np.array([[olho_esq[0]-3, centro_y+1], [olho_esq[0], centro_y-2], [olho_esq[0]+3, centro_y+1]], np.int32)
            cv2.polylines(canvas, [pts_e], False, self.COR_PIXEL, 1)
            # Dir
            pts_d = np.array([[olho_dir[0]-3, centro_y+1], [olho_dir[0], centro_y-2], [olho_dir[0]+3, centro_y+1]], np.int32)
            cv2.polylines(canvas, [pts_d], False, self.COR_PIXEL, 1)
            
            # Boca sorrindo (Pixel único no meio)
            canvas[centro_y+3, centro_x] = (255, 200, 0) # BGR

        elif self.emotion == "SURPRESA":
            # Quadrados grandes vazados O O
            cv2.rectangle(canvas, (olho_esq[0]-3, centro_y-3), (olho_esq[0]+3, centro_y+3), self.COR_PIXEL, 1)
            cv2.rectangle(canvas, (olho_dir[0]-3, centro_y-3), (olho_dir[0]+3, centro_y+3), self.COR_PIXEL, 1)
            # Boquinha
            cv2.rectangle(canvas, (centro_x-1, centro_y+4), (centro_x+1, centro_y+6), self.COR_PIXEL, 1)

        elif self.emotion == "DESCONFIADA":
            # Olho esquerdo normal (retângulo cheio)
            cv2.rectangle(canvas, (olho_esq[0]-2, centro_y-3), (olho_esq[0]+2, centro_y+3), self.COR_PIXEL, -1)
            # Olho direito semicerrado (linha)
            cv2.line(canvas, (olho_dir[0]-3, centro_y), (olho_dir[0]+3, centro_y), self.COR_PIXEL, 1)
            # Boca torta
            cv2.line(canvas, (centro_x-2, centro_y+5), (centro_x+2, centro_y+4), self.COR_PIXEL, 1)

        elif self.emotion == "BRAVA":
            # Olhos com sobrancelha diagonal > <
            # Olho Esq
            cv2.rectangle(canvas, (olho_esq[0]-2, centro_y-2), (olho_esq[0]+2, centro_y+2), self.COR_PIXEL, -1)
            cv2.line(canvas, (olho_esq[0]-3, centro_y-4), (olho_esq[0]+3, centro_y-1), self.COR_PIXEL, 1)
            # Olho Dir
            cv2.rectangle(canvas, (olho_dir[0]-2, centro_y-2), (olho_dir[0]+2, centro_y+2), self.COR_PIXEL, -1)
            cv2.line(canvas, (olho_dir[0]-3, centro_y-1), (olho_dir[0]+3, centro_y-4), self.COR_PIXEL, 1)
            
            # Bochechas vermelhas de raiva
            cv2.rectangle(canvas, (olho_esq[0]-5, centro_y+3), (olho_esq[0]-3, centro_y+5), (0, 0, 255), -1) # Vermelho puro
            cv2.rectangle(canvas, (olho_dir[0]+3, centro_y+3), (olho_dir[0]+5, centro_y+5), (0, 0, 255), -1)

        else: # NEUTRO
            # Olhos retangulares normais (Estilo Wall-E / Eve)
            # Brilho no olho (Pixel branco)
            cv2.rectangle(canvas, (olho_esq[0]-2, centro_y-3), (olho_esq[0]+2, centro_y+3), self.COR_PIXEL, -1)
            canvas[centro_y-2, olho_esq[0]+1] = self.COR_BRANCO # Brilho
            
            cv2.rectangle(canvas, (olho_dir[0]-2, centro_y-3), (olho_dir[0]+2, centro_y+3), self.COR_PIXEL, -1)
            canvas[centro_y-2, olho_dir[0]+1] = self.COR_BRANCO # Brilho

        # --- A MÁGICA DO UPSCALING (AUMENTAR SEM BORRAR) ---
        # Aqui transformamos 64x32 em 640x320 mantendo os quadrados
        big_screen = cv2.resize(canvas, (self.w_low * self.scale, self.h_low * self.scale), interpolation=cv2.INTER_NEAREST)
        
        # Instruções na tela
        cv2.putText(big_screen, f"EMOCAO: {self.emotion}", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (100, 100, 100), 2)
        
        return big_screen

# --- LOOP PRINCIPAL ---
face = PixelFace()

print("👾 Pixel Face Iniciada!")
print("1=Neutro, 2=Feliz, 3=Apaixonada, 4=Brava, 5=Surpresa, 6=Desconfiada")

while True:
    frame = face.update()
    cv2.imshow("ChibiBot Retro Display", frame)
    
    key = cv2.waitKey(16) & 0xFF
    if key == 27: break
    
    # Teclas para mudar emoção
    elif key == ord('1'): face.emotion = "NEUTRO"
    elif key == ord('2'): face.emotion = "FELIZ"
    elif key == ord('3'): face.emotion = "APAIXONADA"
    elif key == ord('4'): face.emotion = "BRAVA"
    elif key == ord('5'): face.emotion = "SURPRESA"
    elif key == ord('6'): face.emotion = "DESCONFIADA"

cv2.destroyAllWindows()