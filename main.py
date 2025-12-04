import torch
import torch.nn as nn
import torch.optim as optim

# --- 1. PREPARAÇÃO DOS DADOS ---
# Frases simples para treino (Input) e suas etiquetas (Target)
# 1 = Positivo, 0 = Negativo
dados_brutos = [
    ("eu amo isso", 1.0),
    ("isso é otimo", 1.0),
    ("estou muito feliz", 1.0),
    ("que dia lindo", 1.0),
    ("eu odeio isso", 0.0),
    ("isso é terrivel", 0.0),
    ("estou muito triste", 0.0),
    ("que dia feio", 0.0)
]

# Precisamos transformar texto em números (o computador só entende números)
# Vamos criar um vocabulário simples
vocabulario = {
    "eu": 0, "amo": 1, "isso": 2, "é": 3, "otimo": 4,
    "estou": 5, "muito": 6, "feliz": 7, "que": 8, "dia": 9,
    "lindo": 10, "odeio": 11, "terrivel": 12, "triste": 13, "feio": 14
}

def frase_para_tensor(frase):
    # Transforma a frase em uma lista de números baseada no vocabulário
    # Isso é chamado de "Bag of Words" simplificado
    palavras = frase.split()
    vetor = [0] * len(vocabulario) # Cria um vetor cheio de zeros
    for palavra in palavras:
        if palavra in vocabulario:
            idx = vocabulario[palavra]
            vetor[idx] = 1 # Marca 1 se a palavra existe na frase
    return torch.tensor(vetor, dtype=torch.float32)

# --- 2. O MODELO (O CÉREBRO) ---
class MinhaRedeNeural(nn.Module):
    def __init__(self):
        super(MinhaRedeNeural, self).__init__()
        # Camada de Entrada -> Camada Oculta (5 neurônios)
        self.camada1 = nn.Linear(len(vocabulario), 5) 
        # Camada Oculta -> Saída (1 neurônio: nota entre 0 e 1)
        self.camada2 = nn.Linear(5, 1) 
        # Funções de ativação (decidem se o neurônio "dispara")
        self.relu = nn.ReLU()      # Ajuda a aprender padrões não lineares
        self.sigmoid = nn.Sigmoid() # Espreme o resultado final entre 0 e 1

    def forward(self, x):
        # O caminho que o dado faz dentro da IA
        x = self.camada1(x)
        x = self.relu(x)
        x = self.camada2(x)
        x = self.sigmoid(x)
        return x

# Inicializa a IA, o critério de erro e o otimizador
modelo = MinhaRedeNeural()
criterio = nn.BCELoss()  # Binary Cross Entropy (Usado para sim/não)
otimizador = optim.SGD(modelo.parameters(), lr=0.1) # Stochastic Gradient Descent

# --- 3. O TREINAMENTO (A ESCOLA) ---
print("Treinando a IA...")
for epoca in range(1000): # Vamos passar pelos dados 1000 vezes
    erro_total = 0
    for frase, etiqueta in dados_brutos:
        # A. Preparar o dado
        input_tensor = frase_para_tensor(frase)
        target_tensor = torch.tensor([etiqueta], dtype=torch.float32)

        # B. Zerar o gradiente (limpar a memória da passada anterior)
        otimizador.zero_grad()

        # C. Forward (A IA faz um chute)
        chute = modelo(input_tensor)

        # D. Calcular o erro (Quão longe o chute estava da verdade?)
        loss = criterio(chute, target_tensor)

        # E. Backward (A mágica: aprender com o erro e ajustar os pesos)
        loss.backward()
        otimizador.step()
        
        erro_total += loss.item()

    if epoca % 100 == 0:
        print(f"Época {epoca}: Erro = {erro_total:.4f}")

# --- 4. TESTE (USANDO A IA) ---
print("\n--- Testando a IA ---")

def testar(frase):
    with torch.no_grad(): # Não precisamos treinar, só usar
        tensor = frase_para_tensor(frase)
        resultado = modelo(tensor)
        sentimento = "Positivo" if resultado.item() > 0.5 else "Negativo"
        print(f"Frase: '{frase}' -> Confiança: {resultado.item():.4f} -> {sentimento}")

# Testando com frases que ela conhece e uma nova (se tiver palavras do vocabulario)
testar("eu amo isso")
testar("estou muito triste")
testar("dia lindo") # Frase nova composta por palavras conhecidas

import torch
import torch.nn as nn

# 1. Defina a estrutura (tem que ser igual à que você treinou)
class MinhaRedeNeural(nn.Module):
    def __init__(self):
        super(MinhaRedeNeural, self).__init__()
        self.camada1 = nn.Linear(15, 5) # 15 é o tamanho do vocabulario
        self.camada2 = nn.Linear(5, 1)
        self.relu = nn.ReLU()
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        x = self.camada1(x)
        x = self.relu(x)
        x = self.camada2(x)
        x = self.sigmoid(x)
        return x

# ... (todo o seu código de treinamento vem antes disso) ...

# --- 4. TESTE RÁPIDO ---
testar("eu amo isso")

# --- 5. SALVAR (O passo que faltava ou estava fora de ordem) ---
print("Salvando o modelo...")
torch.save(modelo.state_dict(), "minha_primeira_ia.pth") 
# O comando acima CRIA o arquivo no seu computador.

# --- 6. CARREGAR (Opcional: Teste de carregamento) ---
print("Carregando modelo salvo...")

# Cria uma nova instância "vazia"
modelo_carregado = MinhaRedeNeural() 

# Agora sim o arquivo existe, então não dará erro!
modelo_carregado.load_state_dict(torch.load("minha_primeira_ia.pth")) 
modelo_carregado.eval()

print("Modelo carregado com sucesso!")