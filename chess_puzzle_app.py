"""Lichess Puzzle GUI — a Tkinter app for browsing and solving Lichess puzzles."""
import os
import random
import sys
import tkinter as tk
from tkinter import messagebox

import chess
import chess.svg
import pandas as pd
from cairosvg import svg2png
from PIL import ImageTk

CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lichess_db_puzzle.csv")
BOARD_SIZE = 360


def load_puzzles_from_csv(csv_file: str) -> pd.DataFrame:
    if not os.path.exists(csv_file):
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Puzzle database not found",
            f"Couldn't find '{csv_file}'.\n\n"
            "Download the puzzle database from https://database.lichess.org/#puzzles, "
            "decompress the .zst file, and place the resulting CSV next to this script "
            f"(or update CSV_FILE in {os.path.basename(__file__)}).",
        )
        root.destroy()
        sys.exit(1)
    return pd.read_csv(csv_file)


def preprocess_uci_move(uci_move: str) -> str:
    return "".join(filter(str.isalnum, uci_move))


def pick_random_puzzle(df: pd.DataFrame) -> pd.Series:
    return df.iloc[random.randint(0, len(df) - 1)]


class ChessPuzzleApp:
    def __init__(self, csv_file: str):
        self.puzzle_data = load_puzzles_from_csv(csv_file)

        self.solved_count = 0
        self.seen_count = 0

        self.root = tk.Tk()
        self.root.title("Lichess Puzzle Trainer")
        self.root.geometry("420x680")
        self.root.resizable(False, False)
        self.root.configure(bg="#2e2e2e")

        self._build_ui()
        self.load_next_puzzle()
        self.root.mainloop()

    # ---------------------------------------------------------------- UI --
    def _build_ui(self):
        header = tk.Frame(self.root, bg="#2e2e2e")
        header.pack(fill="x", pady=(12, 4))

        self.rating_label = tk.Label(
            header, text="", font=("Segoe UI", 12, "bold"), fg="#f0f0f0", bg="#2e2e2e"
        )
        self.rating_label.pack()

        self.theme_label = tk.Label(
            header, text="", font=("Segoe UI", 9), fg="#9a9a9a", bg="#2e2e2e", wraplength=380
        )
        self.theme_label.pack()

        self.turn_label = tk.Label(
            header, text="", font=("Segoe UI", 10, "italic"), fg="#6fbf73", bg="#2e2e2e"
        )
        self.turn_label.pack(pady=(2, 0))

        self.canvas = tk.Canvas(
            self.root, width=BOARD_SIZE, height=BOARD_SIZE, bg="#2e2e2e", highlightthickness=0
        )
        self.canvas.pack(pady=10)

        nav = tk.Frame(self.root, bg="#2e2e2e")
        nav.pack(pady=4)

        self.prev_button = tk.Button(
            nav, text="<< Previous", width=12, command=self.load_prev_move, state=tk.DISABLED
        )
        self.prev_button.grid(row=0, column=0, padx=4)

        self.next_button = tk.Button(
            nav, text="Next >>", width=12, command=self.load_next_move, state=tk.DISABLED
        )
        self.next_button.grid(row=0, column=1, padx=4)

        self.next_puzzle_button = tk.Button(
            self.root,
            text="New Puzzle",
            width=20,
            bg="#3d7ab5",
            fg="white",
            command=self.load_next_puzzle,
        )
        self.next_puzzle_button.pack(pady=(10, 4))

        self.score_label = tk.Label(
            self.root, text="", font=("Segoe UI", 9), fg="#9a9a9a", bg="#2e2e2e"
        )
        self.score_label.pack(pady=(6, 0))

    # ----------------------------------------------------------- render --
    def display_chessboard(self, fen: str):
        board = chess.Board(fen)
        svg_data = chess.svg.board(board=board, size=BOARD_SIZE)
        png_data = svg2png(bytestring=svg_data.encode("utf-8"))
        tk_img = ImageTk.PhotoImage(data=png_data)
        self.canvas.create_image(0, 0, anchor=tk.NW, image=tk_img)
        self.canvas.image = tk_img

    def update_moves(self):
        self.display_current_board()

        at_last_move = self.move_index >= len(self.uci_moves) - 1
        self.next_button.config(state=tk.DISABLED if at_last_move else tk.NORMAL)
        self.prev_button.config(state=tk.DISABLED if self.move_index <= 0 else tk.NORMAL)

        if at_last_move and not self.puzzle_completed:
            self.puzzle_completed = True
            self.solved_count += 1
            self._update_score()

    def display_current_board(self):
        board = chess.Board(self.fen)
        for uci_move in self.uci_moves[: self.move_index + 1]:
            move = chess.Move.from_uci(uci_move)
            if move in board.legal_moves:
                board.push(move)
        to_play_color = "White to move" if board.turn == chess.WHITE else "Black to move"
        self.turn_label.config(text=to_play_color)
        self.display_chessboard(board.fen())

    def _update_score(self):
        self.score_label.config(text=f"Puzzles seen: {self.seen_count}   |   Completed: {self.solved_count}")

    # ------------------------------------------------------------- data --
    def load_next_puzzle(self):
        self.puzzle = pick_random_puzzle(self.puzzle_data)
        self.fen = self.puzzle.get("FEN", "")
        self.uci_moves = [preprocess_uci_move(m) for m in str(self.puzzle.get("Moves", "")).split()]

        rating = self.puzzle.get("Rating", "?")
        themes = self.puzzle.get("Themes", "")
        self.rating_label.config(text=f"Rating: {rating}")
        self.theme_label.config(text=themes)

        self.move_index = 0
        self.puzzle_completed = False
        self.seen_count += 1
        self.next_button.config(state=tk.NORMAL)
        self.prev_button.config(state=tk.DISABLED)

        self.update_moves()
        self._update_score()
        print("Current FEN:", self.fen)

    def load_next_move(self):
        self.move_index += 1
        self.update_moves()

    def load_prev_move(self):
        self.move_index -= 1
        self.update_moves()


if __name__ == "__main__":
    ChessPuzzleApp(CSV_FILE)
