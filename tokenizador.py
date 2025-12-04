import torch

class TokenizadorSimples:
    def __init__(self):
        # Começamos com os tokens especiais obrigatórios
        self.palavra_para_id = {
            "<PAD>": 0,  # Padding (para preencher espaço vazio)
            "<UNK>": 1   # Unknown (para palavras que a IA não conhece)
        }
        self.id_para_palavra = {0: "<PAD>", 1: "<UNK>"}
        self.contador = 2 # Começamos a contar do 2 (0 e 1 já usados)

    def treinar(self, lista_de_frases):
        """Lê todos os textos e aprende o vocabulário"""
        print("--- Treinando Tokenizador ---")
        for frase in lista_de_frases:
            # Simples: deixa minúsculo e separa por espaço
            palavras = frase.lower().split() 
            for p in palavras:
                if p not in self.palavra_para_id:
                    self.palavra_para_id[p] = self.contador
                    self.id_para_palavra[self.contador] = p
                    self.contador += 1
        print(f"Vocabulário aprendido: {len(self.palavra_para_id)} palavras.")

    def encode(self, frase):
        """Transforma Texto -> Números (Trata palavras desconhecidas)"""
        palavras = frase.lower().split()
        indices = []
        for p in palavras:
            # Se a palavra existe, pega o ID. Se não, pega o ID do <UNK> (1)
            idx = self.palavra_para_id.get(p, 1) 
            indices.append(idx)
        return torch.tensor(indices, dtype=torch.long).unsqueeze(0)

    def decode(self, lista_ids):
        """Transforma Números -> Texto (Para a gente ler a resposta depois)"""
        # Remove a dimensão extra se tiver e converte para lista python
        if isinstance(lista_ids, torch.Tensor):
            lista_ids = lista_ids.squeeze().tolist()
            if isinstance(lista_ids, int): # Se for só um número
                lista_ids = [lista_ids]
        
        palavras = [self.id_para_palavra.get(idx, "<UNK>") for idx in lista_ids]
        return " ".join(palavras)

    def tamanho_vocabulario(self):
        return len(self.palavra_para_id)

# --- COMO USAR ISSO NO SEU CÓDIGO ---
# (Pode testar esse bloco isoladamente para entender)

# 1. Seus dados brutos (pode ter mil frases aqui agora)
dados = [
    "eu amo isso",
    "eu não amo isso",
    "o dia está lindo",
    "inteligencia artificial é legal"
]

# 2. Inicializa e treina o tokenizador
tokenizer = TokenizadorSimples()
tokenizer.treinar(dados)

# 3. Teste
print("\n--- Testes do Tokenizador ---")
print(f"Encode 'eu amo': {tokenizer.encode('eu amo')}")

# Teste com palavra que NÃO existe no treino ("cachorro")
# Ele deve usar o número 1 (<UNK>)
print(f"Encode 'eu amo cachorro': {tokenizer.encode('eu amo cachorro')}")

# Teste reverso
vetor = tokenizer.encode('eu amo cachorro')
print(f"Decode: {tokenizer.decode(vetor)}")