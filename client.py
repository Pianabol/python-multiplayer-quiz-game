import socket

HOST = 'localhost'
PORT = 8000

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((HOST, PORT))

msg = client_socket.recv(1024).decode()
print(msg)

nickname = input("Nickname: ")
client_socket.send(nickname.encode())

while True:
    try:
        server_msg = client_socket.recv(2048).decode()
        if not server_msg:
            break

        print(server_msg)

        if "QUESTION:" in server_msg:
            answer = input("Cevabın (A/B/C/D): ").strip().upper()
            client_socket.send(answer.encode())

    except KeyboardInterrupt:
        print("\n[!] Bağlantı kesildi.")
        break
    except:
        print("\n[!] Sunucu ile bağlantı kaybedildi.")
        break

client_socket.close()
