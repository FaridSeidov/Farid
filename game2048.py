import tkinter as tk
import random
import json
import os
from tkinter import messagebox

class Game2048:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("2048")
        self.root.geometry("550x650")  # ИСПРАВЛЕНО
        self.root.resizable(False, False)
        self.root.configure(bg="#BBADA0")

        self.board = [[0, 0, 0, 0] for _ in range(4)]
        self.score = 0
        self.best_score = self.load_best_score()
        self.history = []

        self.create_widgets()
        self.add_new_tile()
        self.add_new_tile()
        self.update_display()

        self.root.bind("<Left>", lambda e: self.move("left"))
        self.root.bind("<Right>", lambda e: self.move("right"))
        self.root.bind("<Up>", lambda e: self.move("up"))
        self.root.bind("<Down>", lambda e: self.move("down"))

        self.root.mainloop()

    def create_widgets(self):
        top_frame = tk.Frame(self.root, bg="#BBADA0")
        top_frame.pack(pady=10, padx=10, fill="x")

        title = tk.Label(top_frame, text="2048", font=("Helvetica", 36, "bold"),
                         bg="#BBADA0", fg="#776E65")
        title.pack(side="left", padx=20)

        score_frame = tk.Frame(top_frame, bg="#BBADA0")
        score_frame.pack(side="right")

        self.score_label = tk.Label(score_frame, text=f"Счёт: {self.score}",
                                    font=("Helvetica", 16, "bold"),
                                    bg="#BBADA0", fg="#776E65")
        self.score_label.pack(anchor="e")

        self.best_label = tk.Label(score_frame, text=f"Рекорд: {self.best_score}",
                                   font=("Helvetica", 14),
                                   bg="#BBADA0", fg="#776E65")
        self.best_label.pack(anchor="e")

        button_frame = tk.Frame(self.root, bg="#BBADA0")
        button_frame.pack(pady=5)

        self.undo_btn = tk.Button(button_frame, text="↩ Отмена", font=("Helvetica", 12, "bold"),
                                  bg="#8F7A66", fg="white", padx=15, pady=5,
                                  command=self.undo_move, cursor="hand2")
        self.undo_btn.pack(side="left", padx=10)

        self.new_btn = tk.Button(button_frame, text="Новая игра", font=("Helvetica", 12, "bold"),
                                 bg="#8F7A66", fg="white", padx=15, pady=5,
                                 command=self.new_game, cursor="hand2")
        self.new_btn.pack(side="left", padx=10)

        self.game_frame = tk.Frame(self.root, bg="#BBADA0")
        self.game_frame.pack(pady=20)

        self.cells = []
        for i in range(4):
            row = []
            for j in range(4):
                canvas = tk.Canvas(self.game_frame, width=100, height=100,
                                   bg="#CDC1B4", highlightthickness=2,
                                   highlightbackground="#BBADA0")
                canvas.grid(row=i, column=j, padx=5, pady=5)
                text_id = canvas.create_text(50, 50, text="",
                                             font=("Helvetica", 32, "bold"),
                                             fill="#776E65")
                row.append((canvas, text_id))
            self.cells.append(row)

    def get_color(self, value):
        colors = {
            0: "#CDC1B4", 2: "#EEE4DA", 4: "#EDE0C8", 8: "#F2B179",
            16: "#F59563", 32: "#F67C5F", 64: "#F65E3B", 128: "#EDCF72",
            256: "#EDCC61", 512: "#EDC850", 1024: "#EDC53F", 2048: "#EDC22E"
        }
        return colors.get(value, "#EDC22E")

    def get_text_color(self, value):
        return "#776E65" if value in [2, 4] else "#F9F6F2"

    def add_new_tile(self):
        empty = [(i, j) for i in range(4) for j in range(4) if self.board[i][j] == 0]
        if empty:
            i, j = random.choice(empty)
            self.board[i][j] = 2 if random.random() < 0.9 else 4

    def save_state(self):
        self.history.append((
            [row[:] for row in self.board],
            self.score
        ))
        if len(self.history) > 20:
            self.history.pop(0)

    def undo_move(self):
        if not self.history:
            return
        self.board, self.score = self.history.pop()
        self.update_display()

    def load_best_score(self):
        if os.path.exists("best_score.json"):
            with open("best_score.json", "r") as f:
                data = json.load(f)
                return data.get("best_score", 0)
        return 0

    def save_best_score(self):
        with open("best_score.json", "w") as f:
            json.dump({"best_score": self.best_score}, f)

    def update_display(self):
        for i in range(4):
            for j in range(4):
                value = self.board[i][j]
                canvas, text_id = self.cells[i][j]
                canvas.configure(bg=self.get_color(value))
                if value == 0:
                    canvas.itemconfig(text_id, text="")
                else:
                    canvas.itemconfig(text_id, text=str(value),
                                      fill=self.get_text_color(value))
        self.score_label.config(text=f"Счёт: {self.score}")
        if self.score > self.best_score:
            self.best_score = self.score
            self.save_best_score()
        self.best_label.config(text=f"Рекорд: {self.best_score}")

    def compress(self, row):
        new = [x for x in row if x != 0]
        new += [0] * (4 - len(new))
        return new

    def merge(self, row):
        for i in range(3):
            if row[i] != 0 and row[i] == row[i + 1]:
                row[i] *= 2
                self.score += row[i]
                row[i + 1] = 0
        return row

    def move_left(self):
        changed = False
        for i in range(4):
            old = self.board[i][:]
            new = self.compress(self.board[i])
            new = self.merge(new)
            new = self.compress(new)
            self.board[i] = new
            if old != self.board[i]:
                changed = True
        return changed

    def move_right(self):
        changed = False
        for i in range(4):
            old = self.board[i][:]
            new = self.board[i][::-1]
            new = self.compress(new)
            new = self.merge(new)
            new = self.compress(new)
            self.board[i] = new[::-1]
            if old != self.board[i]:
                changed = True
        return changed

    def move_up(self):
        changed = False
        for j in range(4):
            col = [self.board[i][j] for i in range(4)]
            old = col[:]
            new = self.compress(col)
            new = self.merge(new)
            new = self.compress(new)
            if old != new:
                changed = True
            for i in range(4):
                self.board[i][j] = new[i]
        return changed

    def move_down(self):
        changed = False
        for j in range(4):
            col = [self.board[i][j] for i in range(4)][::-1]
            old = col[:]
            new = self.compress(col)
            new = self.merge(new)
            new = self.compress(new)
            if old != new:
                changed = True
            new = new[::-1]
            for i in range(4):
                self.board[i][j] = new[i]
        return changed

    def check_game_over(self):
        for i in range(4):
            for j in range(4):
                if self.board[i][j] == 0:
                    return False
                if j < 3 and self.board[i][j] == self.board[i][j + 1]:
                    return False
                if i < 3 and self.board[i][j] == self.board[i + 1][j]:
                    return False
        return True

    def move(self, direction):
        self.save_state()
        if direction == "left":
            changed = self.move_left()
        elif direction == "right":
            changed = self.move_right()
        elif direction == "up":
            changed = self.move_up()
        elif direction == "down":
            changed = self.move_down()
        else:
            return

        if changed:
            self.add_new_tile()
            self.update_display()
            if self.check_game_over():
                if messagebox.askyesno("Игра окончена", f"Счёт: {self.score}\nНовая игра?"):
                    self.new_game()
        else:
            self.history.pop()

    def new_game(self):
        self.board = [[0, 0, 0, 0] for _ in range(4)]
        self.score = 0
        self.history.clear()
        self.add_new_tile()
        self.add_new_tile()
        self.update_display()

if __name__ == "__main__":
    Game2048()