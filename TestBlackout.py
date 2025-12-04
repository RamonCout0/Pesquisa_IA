import ollama
import time

class VirtualRobotBrain:
    def __init__(self):
        # Configuração dos Modelos
        self.model_online = "llama3.2"   # Representa o PC Servidor
        self.model_offline = "tinyllama" # Representa o Raspberry Pi
        
        # Histórico de conversa
        self.history = []
        self.system_prompt = "Você é a ChibiBot. Responda de forma fofa e curta."

    def think(self, user_text, simulate_network_fail=False):
        """
        simulate_network_fail: Se True, finge que o Wi-Fi caiu para testar o TinyLlama.
        """
        
        self.history.append({'role': 'user', 'content': user_text})
        messages = [{'role': 'system', 'content': self.system_prompt}] + self.history[-5:]

        response_content = ""
        used_model = ""

        print(f"\n🧠 Pensando... (Simulação de Rede Quebrada: {simulate_network_fail})")

        try:
            # LÓGICA DE TENTATIVA DE CONEXÃO
            if simulate_network_fail:
                raise ConnectionError("Simulação: O cabo da internet foi cortado! ✂️")

            # Tenta usar o modelo inteligente (Online)
            start_time = time.time()
            response = ollama.chat(model=self.model_online, messages=messages)
            response_content = response['message']['content']
            used_model = self.model_online
            duration = time.time() - start_time
            print(f"✅ Conectado ao Servidor Nuvem! ({duration:.2f}s)")

        except Exception as e:
            # FALLBACK - Ativa o modo de sobrevivência
            print(f"⚠️ FALHA DE REDE DETECTADA: {e}")
            print("🔄 Ativando Cérebro de Emergência (Local)...")
            
            start_time = time.time()
            # Usa o modelo leve que estaria dentro do Raspberry Pi
            response = ollama.chat(model=self.model_offline, messages=messages)
            response_content = response['message']['content']
            used_model = self.model_offline
            duration = time.time() - start_time
            
            # Adiciona um marcador visual para você saber que está no modo "burrinho"
            response_content += " [Modo Offline 💾]"

        # Salva e retorna
        self.history.append({'role': 'assistant', 'content': response_content})
        return response_content, used_model

# --- SIMULAÇÃO ---
if __name__ == "__main__":
    bot = VirtualRobotBrain()
    
    print("--- INICIANDO SIMULAÇÃO CHIBI BOT ---")
    print("Digite 'off' para simular que a internet caiu.")
    print("Digite 'on' para simular internet normal.")
    print("Digite 'sair' para encerrar.\n")

    rede_caiu = False # Começa com internet "funcionando"

    while True:
        comando = input("\n👤 Você: ")
        
        if comando.lower() == 'sair':
            break
        elif comando.lower() == 'off':
            rede_caiu = True
            print("🚨 SIMULAÇÃO: INTERNET DESCONECTADA! 🚨")
            continue
        elif comando.lower() == 'on':
            rede_caiu = False
            print("🟢 SIMULAÇÃO: INTERNET RESTABELECIDA!")
            continue

        resposta, modelo = bot.think(comando, simulate_network_fail=rede_caiu)
        
        print(f"🤖 Chibi ({modelo}): {resposta}")