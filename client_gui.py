import socket
import threading
import tkinter as tk
from tkinter import simpledialog

BG_COLOR = "#ffffff"
FG_COLOR = "#000000"
BTN_COLOR = "#cccccc"
HOVER_COLOR = "#555555"

HOST = '127.0.0.1'
PORT = 8000

class QuizClient:
    def __init__(self, master):
        self.master = master
        self.master.title("Quiz Client GUI")
        self.master.geometry("600x400")
        self.master.configure(bg=BG_COLOR)

        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.nickname = ""

        self.question_label = tk.Label(master, text="Waiting for server...", font=("Helvetica", 14),
                                       bg=BG_COLOR, fg=FG_COLOR, wraplength=500, justify="center")
        self.question_label.pack(pady=(30, 20))

        self.button_frame = tk.Frame(master, bg=BG_COLOR)
        self.button_frame.pack()

        self.buttons = []
        for i in range(4):
            btn = tk.Button(self.button_frame, text="", width=40, font=("Helvetica", 12),
                            bg=BTN_COLOR, fg=FG_COLOR, activebackground=HOVER_COLOR,
                            relief="flat", command=lambda i=i: self.send_answer(i))
            btn.grid(row=i, column=0, padx=5, pady=5)
            self.buttons.append(btn)

        self.status_label = tk.Label(master, text="", font=("Helvetica", 11), bg=BG_COLOR, fg="#333333")
        self.status_label.pack(pady=15)

        self.connect_to_server()

    def connect_to_server(self):
        try:
            self.client_socket.connect((HOST, PORT))
            self.status_label.config(text="Connected to server")
            threading.Thread(target=self.receive_messages, daemon=True).start()
        except Exception as e:
            self.question_label.config(text="❌ Connection failed")
            self.status_label.config(text=str(e))

    def receive_messages(self):
        while True:
            try:
                message = self.client_socket.recv(2048).decode()
                print("[SERVER] >>", message)

                if "Welcome! Please enter your nickname" in message:
                    self.nickname = simpledialog.askstring("Nickname", "Enter your nickname:", parent=self.master)
                    if not self.nickname:
                        self.client_socket.close()
                        self.master.destroy()
                        return
                    self.client_socket.send(self.nickname.encode())

                elif "QUESTION:" in message:
                    self.display_question(message)

                elif "Final Scores:" in message:
                    self.show_final_scores(message)
                    break

                elif "[SCORE]" in message:
                    self.status_label.config(text=message)

            except Exception as e:
                print("[ERROR]", e)
                self.question_label.config(text="Disconnected from server")
                break

    def display_question(self, raw_msg):
        lines = raw_msg.strip().split('\n')
        question_text = ""
        options = []

        for line in lines:
            line = line.strip()
            if not line:
                continue
            if "QUESTION:" in line or "Your answer" in line or "You have" in line:
                continue
            if line[0] in ["A", "B", "C", "D"] and ")" in line:
                options.append(line)
            elif not question_text:
                question_text = line

        if question_text and len(options) == 4:
            self.question_label.config(text=f"Merhabalar, hoş geldiniz!\n\n{question_text}")
            for i in range(4):
                self.buttons[i].config(text=options[i], state="normal")
        else:
            self.question_label.config(text="❌ Soru düzgün alınamadı.")

    def send_answer(self, index):
        option = ["A", "B", "C", "D"][index]
        self.client_socket.send(option.encode())
        for btn in self.buttons:
            btn.config(state="disabled")
        self.status_label.config(text=f"Answer sent: {option}")

    def show_final_scores(self, message):
        self.question_label.config(text=message)
        for btn in self.buttons:
            btn.config(state="disabled")
        self.status_label.config(text="🏁 Quiz finished!")
        self.client_socket.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = QuizClient(root)
    root.mainloop()
