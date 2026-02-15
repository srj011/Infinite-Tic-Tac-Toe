import tkinter as tk
from tkinter import messagebox
import random
import copy

class InfiniteTicTacToe:
    def __init__(self, root):
        self.root = root
        self.root.title("Infinite Tic-Tac-Toe")
        self.root.geometry("400x600") # Increased height for extra button
        self.root.configure(bg="#2c3e50")
        self.root.resizable(False, False)

        # Game State
        self.turn = 'X'
        self.moves = {'X': [], 'O': []} 
        self.max_moves = 3
        self.game_over = False
        self.ai_mode = False # Default to PvP
        
        # UI Setup
        self.setup_ui()

    def setup_ui(self):
        # Title
        self.title_label = tk.Label(
            self.root, text=f"Player {self.turn}'s Turn", 
            font=("Helvetica", 24, "bold"), bg="#2c3e50", fg="#ecf0f1"
        )
        self.title_label.pack(pady=20)

        # Instructions
        self.info_label = tk.Label(
            self.root, text="Max 3 marks per player.\n4th mark removes the 1st!", 
            font=("Helvetica", 11), bg="#2c3e50", fg="#bdc3c7"
        )
        self.info_label.pack(pady=(0, 20))

        # Game Board Frame
        self.buttons_frame = tk.Frame(self.root, bg="#2c3e50")
        self.buttons_frame.pack()

        # Grid Buttons
        self.buttons = [[None for _ in range(3)] for _ in range(3)]
        for r in range(3):
            for c in range(3):
                btn = tk.Button(
                    self.buttons_frame, text="", font=("Helvetica", 28, "bold"),
                    width=4, height=2,
                    bg="#34495e", fg="white", 
                    activebackground="#2c3e50", activeforeground="white",
                    command=lambda row=r, col=c: self.on_click(row, col)
                )
                btn.grid(row=r, column=c, padx=5, pady=5)
                self.buttons[r][c] = btn

        # Mode Toggle Button
        self.mode_btn = tk.Button(
            self.root, text="Mode: Player vs Player", font=("Helvetica", 10),
            bg="#3498db", fg="white", relief="flat", padx=10,
            command=self.toggle_mode
        )
        self.mode_btn.pack(pady=(20, 5))

        # Reset Button
        self.reset_btn = tk.Button(
            self.root, text="Restart Game", font=("Helvetica", 12, "bold"),
            bg="#e74c3c", fg="white", activebackground="#c0392b", activeforeground="white",
            relief="flat", padx=20, pady=5,
            command=self.reset_game
        )
        self.reset_btn.pack(pady=10)

    def toggle_mode(self):
        self.ai_mode = not self.ai_mode
        text = "Mode: Player vs Computer" if self.ai_mode else "Mode: Player vs Player"
        self.mode_btn.config(text=text)
        self.reset_game()

    def on_click(self, row, col):
        if self.game_over:
            return
        
        # Prevent player from clicking during AI turn
        if self.ai_mode and self.turn == 'O':
            return

        self.process_move(row, col)

    def process_move(self, row, col):
        # 1. Check if valid move (cell empty)
        if self.is_occupied(row, col):
            return

        # 2. Handle Infinite Logic
        player_moves = self.moves[self.turn]
        if len(player_moves) >= self.max_moves:
            player_moves.pop(0)

        # 3. Add new move
        player_moves.append((row, col))
        
        # 4. Check Win
        if self.check_win(self.turn):
            self.update_board_visuals()
            self.title_label.config(text=f"Player {self.turn} Wins!")
            self.highlight_win(self.turn)
            self.game_over = True
            messagebox.showinfo("Game Over", f"Player {self.turn} Wins!")
            return

        # 5. Switch Turn
        self.turn = 'O' if self.turn == 'X' else 'X'
        self.title_label.config(text=f"Player {self.turn}'s Turn")
        self.update_board_visuals()

        # 6. Trigger AI if needed
        if self.ai_mode and self.turn == 'O' and not self.game_over:
            self.root.after(600, self.computer_move)

    def computer_move(self):
        best_move = self.get_best_move()
        if best_move:
            self.process_move(best_move[0], best_move[1])

    def get_best_move(self):
        # AI Logic: Win > Block > Center > Random
        
        # Helper to simulate a move and check result
        def simulate_check(player, r, c):
            # Create a deep copy of moves to simulate safely
            sim_moves = copy.deepcopy(self.moves[player])
            if len(sim_moves) >= self.max_moves:
                sim_moves.pop(0) # Remove oldest
            sim_moves.append((r, c))
            
            # Check win condition manually on simulated list
            pos = set(sim_moves)
            wins = [
                [(0,0), (0,1), (0,2)], [(1,0), (1,1), (1,2)], [(2,0), (2,1), (2,2)],
                [(0,0), (1,0), (2,0)], [(0,1), (1,1), (2,1)], [(0,2), (1,2), (2,2)],
                [(0,0), (1,1), (2,2)], [(0,2), (1,1), (2,0)]
            ]
            for condition in wins:
                if all(p in pos for p in condition):
                    return True
            return False

        available_moves = []
        for r in range(3):
            for c in range(3):
                if not self.is_occupied(r, c):
                    available_moves.append((r, c))

        # 1. Try to Win immediately
        for move in available_moves:
            if simulate_check('O', move[0], move[1]):
                return move

        # 2. Block Opponent Win
        for move in available_moves:
            # Check if Player X would win if they took this spot
            # Note: We simulate X taking the spot, accounting for X's piece removal
            if simulate_check('X', move[0], move[1]):
                return move

        # 3. Take Center if available
        if (1, 1) in available_moves:
            return (1, 1)

        # 4. Random Move
        if available_moves:
            return random.choice(available_moves)
        return None

    def is_occupied(self, r, c):
        for p in ['X', 'O']:
            if (r, c) in self.moves[p]:
                return True
        return False

    def update_board_visuals(self):
        for r in range(3):
            for c in range(3):
                self.buttons[r][c].config(text="", bg="#34495e", fg="white")

        for player, move_list in self.moves.items():
            for idx, (r, c) in enumerate(move_list):
                btn = self.buttons[r][c]
                btn.config(text=player)
                
                if player == 'X':
                    base_bg = "#3498db"
                else:
                    base_bg = "#e67e22"

                if len(move_list) == self.max_moves and idx == 0:
                    btn.config(bg="#95a5a6", fg=base_bg)
                else:
                    btn.config(bg=base_bg, fg="white")

    def check_win(self, player):
        pm = self.moves[player]
        if len(pm) < 3:
            return False
        pos = set(pm)
        wins = [
            [(0,0), (0,1), (0,2)], [(1,0), (1,1), (1,2)], [(2,0), (2,1), (2,2)],
            [(0,0), (1,0), (2,0)], [(0,1), (1,1), (2,1)], [(0,2), (1,2), (2,2)],
            [(0,0), (1,1), (2,2)], [(0,2), (1,1), (2,0)]
        ]
        for condition in wins:
            if all(p in pos for p in condition):
                return True
        return False

    def highlight_win(self, player):
        pm = self.moves[player]
        pos = set(pm)
        wins = [
            [(0,0), (0,1), (0,2)], [(1,0), (1,1), (1,2)], [(2,0), (2,1), (2,2)],
            [(0,0), (1,0), (2,0)], [(0,1), (1,1), (2,1)], [(0,2), (1,2), (2,2)],
            [(0,0), (1,1), (2,2)], [(0,2), (1,1), (2,0)]
        ]
        win_color = "#2ecc71"
        for condition in wins:
            if all(p in pos for p in condition):
                for r, c in condition:
                    self.buttons[r][c].config(bg=win_color, fg="white")

    def reset_game(self):
        self.turn = 'X'
        self.moves = {'X': [], 'O': []}
        self.game_over = False
        self.title_label.config(text=f"Player {self.turn}'s Turn")
        self.update_board_visuals()

if __name__ == "__main__":
    try:
        root = tk.Tk()
        game = InfiniteTicTacToe(root)
        root.mainloop()
    except Exception as e:
        print("Error launching GUI:", e)
