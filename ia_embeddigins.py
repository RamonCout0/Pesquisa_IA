import torch
import torch.nn as nn
import torch.optim as optim

# --- 1. DADOS (Agora só precisamos dos índices, não do vetor cheio de zeros) ---
dados_brutos = [
    ("eu amo isso", 1.0),
    ("isso é otimo", 1.0),
    ("estou muito feliz", 1.0),
    ("que dia lindo", 1.0),
    ("amo muito isso", 1.0), # Frase nova para reforçar "amo"
    ("eu odeio isso", 0.0),
    ("isso é terrivel", 0.0),
    ("estou muito triste", 0.0),
    ("que dia feio", 0.0),
    ("odeio muito isso", 0.0)
]

vocabulario = {
    "eu": 0, "amo": 1, "isso": 2, "é": 3, "otimo": 4,
    "estou": 5, "muito": 6, "feliz": 7, "que": 8, "dia": 9,
    "lindo": 10, "odeio": 11, "terrivel": 12, "triste": 13, "feio": 14,
    "<DESCONHECIDO>": 15, "fantástico": 16 # Importante para palavras que a IA não conhece
}

def frase_para_indices(frase):
    # Em vez de 0s e 1s, retornamos a LISTA de IDs das palavras
    # Ex: "eu amo" -> [0, 1]
    palavras = frase.split()
    indices = [vocabulario.get(p, 15) for p in palavras]
    return torch.tensor(indices, dtype=torch.long) # Embeddings precisam de inteiros (long)

# --- 2. O MODELO COM EMBEDDING ---
class RedeComEmbedding(nn.Module):
    def __init__(self):
        super(RedeComEmbedding, self).__init__()
        # Embedding: 16 palavras possíveis. 
        # Cada palavra será transformada em um vetor de 8 números (dimensão)
        # É como se cada palavra tivesse 8 características matemáticas
        self.embedding = nn.Embedding(num_embeddings=16, embedding_dim=8)
        
        # A entrada da camada linear agora é 8 (o tamanho do embedding)
        self.camada1 = nn.Linear(8, 1) 
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        # 1. Transforma IDs em Vetores Ricos
        # Entrada: [0, 1] ("eu amo")
        # Saída: [[0.1, 0.9...], [0.8, 0.2...]] (Duas linhas de 8 números)
        x = self.embedding(x)
        
        # 2. Média (Pooling)
        # A IA lê a frase inteira e tira uma "média do sentimento"
        # Transforma as várias palavras em um único vetor que resume a frase
        x = x.mean(dim=0) 
        
        # 3. Classificação
        x = self.camada1(x)
        x = self.sigmoid(x)
        return x

modelo = RedeComEmbedding()
criterio = nn.BCELoss()
otimizador = optim.SGD(modelo.parameters(), lr=0.5) # Aumentei um pouco a taxa de aprendizado

# --- 3. TREINAMENTO ---
print("Treinando com Embeddings...")
for epoca in range(500):
    erro_total = 0
    for frase, etiqueta in dados_brutos:
        input_tensor = frase_para_indices(frase)
        target_tensor = torch.tensor([etiqueta], dtype=torch.float32)

        otimizador.zero_grad()
        chute = modelo(input_tensor)
        loss = criterio(chute, target_tensor)
        loss.backward()
        otimizador.step()
        
        erro_total += loss.item()

    if epoca % 100 == 0:
        print(f"Época {epoca}: Erro = {erro_total:.4f}")

# --- 4. TESTE ---
print("\n--- Testando ---")
def testar(frase):
    with torch.no_grad():
        t = frase_para_indices(frase)
        res = modelo(t)
        print(f"'{frase}': {res.item():.4f}")

testar("eu amo isso")
testar("eu odeio isso")
testar("amo dia lindo") # Testando combinações
testar("isso é fantástico") # Palavra nova no vocabulario