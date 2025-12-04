import torch
import torch.nn as nn
import torch.optim as optim

# --- 1. O TOKENIZADOR (O Tradutor Universal) ---
class TokenizadorSimples:
    def __init__(self):
        self.palavra_para_id = {
            "<PAD>": 0,  # Espaço vazio
            "<UNK>": 1   # Palavra desconhecida
        }
        self.contador = 2 

    def treinar(self, lista_de_frases):
        print("--- Treinando Tokenizador (Lendo dados) ---")
        for frase in lista_de_frases:
            palavras = frase.lower().split() 
            for p in palavras:
                if p not in self.palavra_para_id:
                    self.palavra_para_id[p] = self.contador
                    self.contador += 1
        print(f"Vocabulário aprendido: {len(self.palavra_para_id)} palavras únicas.")

    def encode(self, frase):
        palavras = frase.lower().split()
        indices = []
        for p in palavras:
            # Se não conhece a palavra, usa o ID 1 (<UNK>)
            idx = self.palavra_para_id.get(p, 1) 
            indices.append(idx)
        # Retorna tensor com dimensão de lote (1, tamanho_frase)
        return torch.tensor(indices, dtype=torch.long).unsqueeze(0)

# --- 2. DADOS DE TREINO ---
dados_brutos = [
    ("eu amo isso", 1.0),
    ("eu não amo isso", 0.0),
    ("filme otimo", 1.0),
    ("filme não otimo", 0.0),
    ("estou feliz", 1.0),
    ("não estou feliz", 0.0),
    ("isso é terrivel", 0.0),
    ("não é terrivel", 1.0),
    ("que dia lindo", 1.0),
    ("que dia feio", 0.0)
]

# Inicializa e treina o tokenizador ANTES de criar a IA
tokenizer = TokenizadorSimples()
frases_apenas = [f[0] for f in dados_brutos] # Pega só os textos
tokenizer.treinar(frases_apenas)

# --- 3. A IA (LSTM Dinâmica) ---
class RedeLSTM(nn.Module):
    def __init__(self, tamanho_vocabulario):
        super(RedeLSTM, self).__init__()
        # O embedding agora usa o tamanho que o tokenizador descobriu
        self.embedding = nn.Embedding(tamanho_vocabulario, 16) # Vetor de tamanho 16
        
        # Memória LSTM
        self.lstm = nn.LSTM(input_size=16, hidden_size=32, batch_first=True)
        
        # Classificador
        self.camada_saida = nn.Linear(32, 1) 
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        x = self.embedding(x)
        output, (h_n, c_n) = self.lstm(x)
        # Pega o último estado da memória
        memoria_final = h_n[-1]
        x = self.camada_saida(memoria_final)
        x = self.sigmoid(x)
        return x

# Cria a IA passando o tamanho exato do vocabulário aprendido
modelo = RedeLSTM(tokenizer.contador)
criterio = nn.BCELoss()
otimizador = optim.Adam(modelo.parameters(), lr=0.01)

# --- 4. TREINAMENTO ---
print("\n--- Iniciando Treinamento ---")
for epoca in range(200):
    erro_total = 0
    for frase, etiqueta in dados_brutos:
        modelo.zero_grad()
        
        # O tokenizador transforma o texto em números aqui
        input_tensor = tokenizer.encode(frase)
        target = torch.tensor([[etiqueta]], dtype=torch.float32)
        
        chute = modelo(input_tensor)
        loss = criterio(chute, target)
        loss.backward()
        otimizador.step()
        erro_total += loss.item()

    if epoca % 50 == 0:
        print(f"Epoca {epoca}: Erro {erro_total:.4f}")

# --- 5. TESTE DE FOGO (ROBUSTEZ) ---
print("\n--- Testando IA Robusta ---")

def testar(frase):
    with torch.no_grad():
        t = tokenizer.encode(frase)
        res = modelo(t)
        sentimento = "Positivo" if res.item() > 0.5 else "Negativo"
        # Mostra quais IDs foram usados (para você ver o <UNK> funcionando)
        ids = t.tolist()[0]
        print(f"Frase: '{frase}'")
        print(f"IDs: {ids} -> Confiança: {res.item():.4f} ({sentimento})")
        print("-" * 30)

# Teste normal
testar("eu amo isso")

# Teste de negação
testar("eu não amo isso")

# Teste com palavra DESCONHECIDA ("abacate")
# A IA vai ler como: "eu <UNK> amo isso"
# Como "amo" é muito forte, ela deve manter o positivo, ignorando o abacate.
testar("eu abacate amo isso") 

# Teste com palavra desconhecida mudando contexto
# "eu odeio abacate" -> A IA conhece "eu" e "odeio". O "abacate" vira <UNK>.
# Ela deve classificar como Negativo por causa do "odeio".
testar("eu odeio abacate")