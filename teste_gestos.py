import cv2
import mediapipe as mp

# Inicializações
cap = cv2.VideoCapture(0)
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1) # Apenas 1 mão por enquanto
mp_draw = mp.solutions.drawing_utils

# IDs das pontas dos dedos (Polegar, Indicador, Médio, Anelar, Mínimo)
tip_ids = [4, 8, 12, 16, 20]

print("🖐️ Iniciando Detector de Gestos...")

while True:
    success, img = cap.read()
    if not success: break
    
    img = cv2.flip(img, 1) # Espelhar
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    
    lm_list = [] # Lista para guardar as posições (Landmarks)

    if results.multi_hand_landmarks:
        for hand_lms in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)
            
            # Salvar coordenadas de cada ponto
            for id, lm in enumerate(hand_lms.landmark):
                h, w, c = img.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([id, cx, cy])

    # --- A MÁGICA ACONTECE AQUI ---
    if len(lm_list) != 0:
        fingers = []

        # 1. Polegar (Lógica diferente: verifica se está para o lado)
        # Se o ponto 4 (ponta) está à direita do ponto 3 (junta)
        if lm_list[tip_ids[0]][1] > lm_list[tip_ids[0] - 1][1]:
            fingers.append(1)
        else:
            fingers.append(0)

        # 2. Outros 4 dedos (Verifica se a ponta está acima da junta)
        # Lembra: No OpenCV, Y diminui conforme sobe (0 é o topo)
        for id in range(1, 5):
            if lm_list[tip_ids[id]][2] < lm_list[tip_ids[id] - 2][2]:
                fingers.append(1)
            else:
                fingers.append(0)

        # Conta o total
        total_fingers = fingers.count(1)
        
        # Define uma Ação baseada no número
        mensagem = ""
        if total_fingers == 0: mensagem = "MODO: Soco (Atacar)"
        elif total_fingers == 2: mensagem = "MODO: Paz e Amor"
        elif total_fingers == 5: mensagem = "MODO: Tchau / Parar"
        else: mensagem = f"Dedos: {total_fingers}"

        # Mostra na tela
        cv2.rectangle(img, (20, 20), (450, 100), (0, 255, 0), cv2.FILLED)
        cv2.putText(img, mensagem, (45, 75), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 5)

    cv2.imshow("Detector de Gestos da Chibi", img)
    if cv2.waitKey(1) & 0xFF == 27: # ESC para sair
        break

cap.release()
cv2.destroyAllWindows()