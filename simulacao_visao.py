import cv2
import mediapipe as mp
import numpy as np
import time

class ChibiVisionSimulator:
    def __init__(self):
        # Inicializa a captura da webcam (0 é geralmente a câmera padrão)
        self.cap = cv2.VideoCapture(0)
        
        # --- Configuração do MediaPipe (Os "óculos" da IA) ---
        # Detecção de Rosto (rápida e leve)
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(model_selection=0, min_detection_confidence=0.6)
        
        # Detecção de Mãos
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(model_complexity=0, min_detection_confidence=0.5, min_tracking_confidence=0.5)
        
        # Utilitários para desenhar na tela
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles

        # Estado interno do robô simulado
        self.robot_state = "Ocioso"
        self.last_face_center_x = 0.5 # Começa olhando para o centro (0.0 a 1.0)

    def run_simulation(self):
        print("📷 Iniciando Simulação de Visão. Pressione 'ESC' na janela do vídeo para sair.")
        
        while self.cap.isOpened():
            success, image = self.cap.read()
            if not success:
                print("Ignorando frame vazio da câmera.")
                continue

            # 1. PREPARAÇÃO DA IMAGEM
            # Espelha a imagem para ficar mais natural para você
            image = cv2.flip(image, 1)
            # Pega o tamanho da imagem
            h_img, w_img, _ = image.shape
            # Converte BGR (padrão OpenCV) para RGB (padrão MediaPipe)
            image.flags.writeable = False
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

            # 2. PROCESSAMENTO (A IA trabalha aqui)
            face_results = self.face_detection.process(image_rgb)
            hand_results = self.hands.process(image_rgb)

            # Converte de volta para BGR para podermos desenhar por cima
            image.flags.writeable = True
            image = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)

            # --- LÓGICA DO ROBÔ ---
            face_detected = False
            target_x = w_img // 2 # Alvo padrão é o centro
            
            # A. Processar Rostos
            if face_results.detections:
                face_detected = True
                for detection in face_results.detections:
                    # Desenha o quadrado ao redor do rosto
                    self.mp_drawing.draw_detection(image, detection)
                    
                    # Calcula o centro do rosto (nariz aproximado)
                    bboxC = detection.location_data.relative_bounding_box
                    # O centro X é a posição inicial X + metade da largura
                    center_x_rel = bboxC.xmin + (bboxC.width / 2)
                    center_y_rel = bboxC.ymin + (bboxC.height / 2)
                    
                    # Converte para pixels
                    target_x = int(center_x_rel * w_img)
                    target_y = int(center_y_rel * h_img)
                    
                    # Desenha um ponto no "nariz" (o alvo do robô)
                    cv2.circle(image, (target_x, target_y), 10, (0, 255, 255), -1) # Ponto Amarelo

                    # Atualiza estado
                    self.robot_state = "Rastreando Rosto"
            else:
                 self.robot_state = "Procurando Humano..."

            # B. Processar Mãos
            if hand_results.multi_hand_landmarks:
                 for hand_landmarks in hand_results.multi_hand_landmarks:
                    # Desenha o esqueleto da mão
                    self.mp_drawing.draw_landmarks(
                        image,
                        hand_landmarks,
                        self.mp_hands.HAND_CONNECTIONS,
                        self.mp_drawing_styles.get_default_hand_landmarks_style(),
                        self.mp_drawing_styles.get_default_hand_connections_style())
                    self.robot_state = "Analisando Gesto Manual"

            # 3. SIMULAÇÃO DOS MOTORES (Feedback Visual)
            # Desenha uma "mira" central na tela
            center_x, center_y = w_img // 2, h_img // 2
            cv2.line(image, (center_x, 0), (center_x, h_img), (100, 100, 100), 1)
            cv2.line(image, (0, center_y), (w_img, center_y), (100, 100, 100), 1)
            
            # Zona morta (área onde o robô considera que você está centralizado)
            dead_zone = 80 

            # Lógica de movimento simulado
            if face_detected:
                if target_x < (center_x - dead_zone):
                    # Rosto está na esquerda -> Robô deve virar para esquerda
                    cv2.arrowedLine(image, (center_x, center_y), (target_x, center_y), (0, 0, 255), 5)
                    cv2.putText(image, "MOTOR: <-- ESQUERDA", (50, h_img - 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                elif target_x > (center_x + dead_zone):
                    # Rosto está na direita -> Robô deve virar para direita
                    cv2.arrowedLine(image, (center_x, center_y), (target_x, center_y), (0, 0, 255), 5)
                    cv2.putText(image, "MOTOR: DIREITA -->", (w_img - 350, h_img - 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                else:
                    # Centralizado
                    cv2.circle(image, (center_x, center_y), 20, (0, 255, 0), 3) # Círculo Verde
                    cv2.putText(image, "MOTOR: ALVO TRAVADO", (center_x - 150, h_img - 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            # 4. MOSTRAR O RESULTADO FINAL
            # Escreve o estado do robô no topo
            cv2.rectangle(image, (0,0), (w_img, 40), (50,50,50), -1)
            cv2.putText(image, f"STATUS CEREBRO VISUAL: {self.robot_state}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            cv2.imshow('Simulacao de Visao da ChibiBot', image)

            # Pressione ESC para sair
            if cv2.waitKey(5) & 0xFF == 27:
                break

        self.cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    sim = ChibiVisionSimulator()
    sim.run_simulation()