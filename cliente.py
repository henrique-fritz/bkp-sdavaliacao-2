import socket
import time
import random

# --------------------------
# CONFIGURAÇÕES
# --------------------------
# IMPORTANTE: Mude este IP para o endereço da máquina onde o SERVIDOR está rodando.
# Se for na mesma máquina, use '127.0.0.1'.
# Se for em outra máquina na mesma rede, use o IP local dela (ex: '192.168.1.10').
HOST_SERVIDOR = '192.168.0.104' 
PORT_SERVIDOR = 65432

def main():
    # Usando 'with' para garantir que o socket seja fechado automaticamente
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            print("Tentando entrar na barbearia...")
            s.connect((HOST_SERVIDOR, PORT_SERVIDOR))
            
            # Espera a resposta do servidor (até 1024 bytes)
            resposta = s.recv(1024)
            
            if resposta == b'ESPERE':
                print(":white_check_mark: Consegui um lugar! Agora é só aguardar.")
                # O cliente não precisa fazer mais nada, o servidor gerencia o resto.
            elif resposta == b'CHEIO':
                print(":x: A barbearia está cheia. Terei que voltar outra hora.")
            else:
                print(f"Recebi uma resposta inesperada do servidor: {resposta}")

    except ConnectionRefusedError:
        print(":no_entry: Não consegui me conectar ao servidor. A barbearia está fechada?")
    except Exception as e:
        print(f"Ocorreu um erro: {e}")


if __name__ == "__main__":
    # Para simular a chegada de vários clientes de forma aleatória
    # você pode rodar este script em um loop em um terminal separado.
    # Exemplo (em um terminal bash/Linux):
    # while true; do python3 cliente.py; sleep $(shuf -i 1-4 -n 1); done
    main()