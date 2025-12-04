import torch
import torch.nn as nn
import torch.optim as optim

# --- 1. DADOS (Incluindo frases com "NÃO" para testar a lógica) ---
dados_brutos = [
    ("eu amo isso", 1.0),
    ("eu não amo isso", 0.0), # O "não" inverte o sentido!
    ("o filme é otimo", 1.0),
    ("o filme não é otimo", 0.0),
    ("estou feliz", 1.0),
    ("não estou feliz", 0.0),
    ("isso é terrivel", 0.0),
    ("não é terrivel", 1.0) # Dupla negação/inversão difícil
]

# Vocabulário (Note que adicionei padding PAD para frases de tamanhos diferentes)
vocabulario = {
    "<PAD>": 0, "eu": 1, "amo": 2, "isso": 3, "não": 4, 
    "o": 5, "filme": 6, "é": 7, "otimo": 8, "estou": 9, 
    "feliz": 10, "terrivel": 11
}

def frase_para_indices(frase):
    # Transforma frase em índices
    palavras = frase.split()
    indices = [vocabulario.get(p, 0) for p in palavras]
    return torch.tensor(indices, dtype=torch.long).unsqueeze(0) # Adiciona dimensão de lote (Batch)

# --- 2. O MODELO COM MEMÓRIA (LSTM) ---
class RedeComMemoria(nn.Module):
    def __init__(self):
        super(RedeComMemoria, self).__init__()
        # Embedding: transforma números em vetores de significado
        self.embedding = nn.Embedding(len(vocabulario), 8) 
        
        # LSTM: A parte mágica.
        # input_size=8 (tamanho do embedding que entra)
        # hidden_size=16 (tamanho da memória interna da IA)
        # batch_first=True (formato dos dados)
        self.lstm = nn.LSTM(input_size=8, hidden_size=16, batch_first=True)
        
        # Camada final que olha para a memória e decide
        self.camada_saida = nn.Linear(16, 1) 
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        # 1. Gera Embeddings
        x = self.embedding(x) 
        
        # 2. Passa pela LSTM
        # output: o que ela "fala" a cada passo
        # (h_n, c_n): o estado final da memória depois de ler tudo
        output, (h_n, c_n) = self.lstm(x)
        
        # Vamos pegar apenas a memória final (o resumo da frase)
        # h_n[-1] pega a última camada de memória
        memoria_final = h_n[-1]
        
        # 3. Classifica com base na memória final
        x = self.camada_saida(memoria_final)
        x = self.sigmoid(x)
        return x

modelo = RedeComMemoria()
criterio = nn.BCELoss()
otimizador = optim.Adam(modelo.parameters(), lr=0.01) # Adam é melhor que SGD para textos

# --- 3. TREINAMENTO ---
print("Treinando LSTM...")
for epoca in range(300):
    erro_total = 0
    for frase, etiqueta in dados_brutos:
        modelo.zero_grad()
        
        input_tensor = frase_para_indices(frase)
        target = torch.tensor([[etiqueta]], dtype=torch.float32) # Formato [[1.0]]
        
        chute = modelo(input_tensor)
        loss = criterio(chute, target)
        loss.backward()
        otimizador.step()
        erro_total += loss.item()
        
    if epoca % 50 == 0:
        print(f"Época {epoca}: Erro {erro_total:.4f}")

# --- 4. TESTE DE CONTEXTO ---
print("\n--- Teste de Contexto (O Desafio do 'NÃO') ---")
def testar(frase):
    with torch.no_grad():
        t = frase_para_indices(frase)
        res = modelo(t)
        sentimento = "Positivo" if res.item() > 0.5 else "Negativo"
        print(f"'{frase}' -> {res.item():.4f} ({sentimento})")

testar("eu amo isso")
testar("eu não amo isso") # O teste de fogo!
testar("não é terrivel")  # Outro teste difícil