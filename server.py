import socket
import threading
import json
import select
import time

HOST = 'localhost'
PORT = 8000
MIN_CLIENTS = 3

clients = []
scores = {}
questions = []
quiz_started = threading.Event()

with open('questions.json', 'r') as f:
    questions = json.load(f)

def send_message(client_socket, message):
    try:
        client_socket.send(message.encode())
    except:
        pass

def receive_message(client_socket):
    try:
        return client_socket.recv(1024).decode()
    except:
        return ""

def handle_client(client_socket, address):
    try:
        send_message(client_socket, "Welcome! Please enter your nickname:")
        nickname = receive_message(client_socket).strip()
        if not nickname:
            nickname = f"player{len(clients) + 1}"
        scores[nickname] = 0
        clients.append((client_socket, nickname))
        print(f"[+] {nickname} joined from {address} — Total: {len(clients)}")

        if len(clients) == MIN_CLIENTS and not quiz_started.is_set():
            print("[⏳] Minimum players reached. Waiting 15 seconds for additional players...")
            threading.Thread(target=delayed_quiz_start, daemon=True).start()

    except Exception as e:
        print(f"[!] Error handling client {address}: {e}")

def delayed_quiz_start():
    time.sleep(15)
    quiz_started.set()

def quiz_session():
    print("[🎮] Starting quiz session...")

    for q in questions[:5]:
        question_text = q["question"]
        options = q["options"]
        correct_answer = q["answer"]
        full_text = question_text + "\n" + "\n".join(options)

        print(f"\n[📢] Asking: {question_text}")

        current_clients = clients.copy()

        for client_socket, _ in current_clients:
            send_message(client_socket, f"QUESTION:\n{full_text}")

        for client_socket, nickname in current_clients:
            try:
                ready, _, _ = select.select([client_socket], [], [], 10)
                if ready:
                    answer = client_socket.recv(1024).decode().strip().upper()
                    print(f"[{nickname}] answered: {answer}")
                    if answer == correct_answer:
                        scores[nickname] += 1
                        send_message(client_socket, f"[SCORE] Correct ✅ (Answer: {correct_answer})")
                    else:
                        send_message(client_socket, f"[SCORE] Wrong ❌ (Correct: {correct_answer})")
                else:
                    print(f"[{nickname}] did not answer in time.")
                    send_message(client_socket, "[SCORE] ⏱️ Time's up! No answer received.")
            except:
                send_message(client_socket, "[SCORE] ⚠️ Error receiving your answer.")

    leaderboard = "\n\n🏁 Final Scores:\n"
    for nickname, score in scores.items():
        leaderboard += f"{nickname}: {score}\n"

    for client_socket, _ in clients:
        send_message(client_socket, leaderboard)

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[🔌] Server is running on {HOST}:{PORT} and waiting for players...")

    def accept_loop():
        while not quiz_started.is_set():
            client_socket, address = server.accept()
            threading.Thread(target=handle_client, args=(client_socket, address), daemon=True).start()

    threading.Thread(target=accept_loop, daemon=True).start()

    quiz_started.wait()
    print("[✅] Quiz is starting now!")
    quiz_session()

if __name__ == "__main__":
    start_server()
