# servidor.py

import threading
import time
import random
import socket

# --------------------------
# CONFIGURAÇÕES
# --------------------------
HOST = '0.0.0.0'  # Escuta em todas as interfaces de rede disponíveis
PORT = 65432      # Porta para escutar (pode ser qualquer uma acima de 1023)

NUM_CADEIRAS = 5
NUM_BARBEIROS = 2
TEMPO_CORTE = (3, 6)

# --------------------------
# ESTRUTURA DA FILA (Idêntica à original)
# --------------------------
class NoCliente:
    def __init__(self, id_cliente):
        self.id = id_cliente
        self.prox = None

class FilaEncadeada:
    def __init__(self, capacidade):
        self.inicio = None
        self.fim = None
        self.capacidade = capacidade
        self.tamanho = 0

    def cheia(self):
        return self.tamanho >= self.capacidade

    def vazia(self):
        return self.tamanho == 0

    def enfileirar(self, id_cliente):
        if self.cheia():
            return False
        novo = NoCliente(id_cliente)
        if self.fim:
            self.fim.prox = novo
        self.fim = novo
        if not self.inicio:
            self.inicio = novo
        self.tamanho += 1
        return True

    def desenfileirar(self):
        if self.vazia():
            return None
        cliente = self.inicio
        self.inicio = cliente.prox
        if not self.inicio:
            self.fim = None
        self.tamanho -= 1
        return cliente.id

# --------------------------
# SINCRONIZAÇÃO E ESTADO GLOBAL
# --------------------------
fila = FilaEncadeada(NUM_CADEIRAS)
lock = threading.Lock()
cond = threading.Condition(lock)

# --------------------------
# LÓGICA DO SERVIDOR
# --------------------------

# A thread do barbeiro permanece a mesma
def barbeiro(id_barbeiro):
    while True:
        with cond:
            while fila.vazia():
                print(f"💤 Barbeiro {id_barbeiro} dormindo...")
                cond.wait()
            
            # Pega o próximo cliente da fila
            id_cliente = fila.desenfileirar()
            print(f"Barbeiro {id_barbeiro} acordou e chamou Cliente {id_cliente}")
            cond.notify_all() # Notifica sobre a cadeira livre, se houver threads esperando por isso

        # Fora do lock para não prender o sistema durante o corte
        print(f"✂️  Barbeiro {id_barbeiro} cortando cabelo de Cliente {id_cliente}")
        time.sleep(random.uniform(*TEMPO_CORTE))
        print(f"✅ Barbeiro {id_barbeiro} terminou com Cliente {id_cliente}")

# Nova função para lidar com cada conexão de cliente
def handle_client(conn, addr):
    """
    Esta função é executada em uma thread para cada cliente que se conecta.
    """
    id_cliente = f"{addr[0]}:{addr[1]}" # Identifica o cliente pelo seu IP e porta
    print(f"➡️  Cliente {id_cliente} chegou na barbearia.")

    with cond:
        if not fila.enfileirar(id_cliente):
            # Fila está cheia, avisa o cliente e fecha a conexão
            print(f"❌ Cliente {id_cliente} foi embora (sem cadeira)")
            conn.sendall(b'CHEIO') # Envia a mensagem de recusa
        else:
            # Conseguiu um lugar, avisa o cliente
            print(f"💺 Cliente {id_cliente} sentou para esperar")
            conn.sendall(b'ESPERE') # Envia a mensagem de aceite
            cond.notify() # Acorda um barbeiro se houver algum dormindo

    conn.close() # Fecha a conexão com este cliente

# --------------------------
# INICIALIZAÇÃO DO SERVIDOR
# --------------------------
def iniciar_servidor():
    # Inicia as threads dos barbeiros em background
    for i in range(NUM_BARBEIROS):
        threading.Thread(target=barbeiro, args=(i + 1,), daemon=True).start()
    
    # Configura o socket para escutar por conexões
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"💈 Barbearia aberta! Servidor escutando em {HOST}:{PORT}")

        # Loop principal para aceitar novas conexões de clientes
        while True:
            conn, addr = s.accept()
            # Para cada nova conexão, inicia uma thread para lidar com ela
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

if __name__ == "__main__":
    iniciar_servidor()