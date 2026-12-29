"""Towers of Hanoi: watch an algorithm solve it, or play it yourself with AI hints."""

import threading
import tkinter as tk
from queue import Empty, Queue

from search import astar, bfs, misplaced, to_state
from solver import hanoi, is_legal, optimal_moves

MIN_DISKS, MAX_DISKS, DEFAULT_DISKS = 1, 10, 5
PEG_X = {"A": 200, "B": 400, "C": 600}
COLORS = ["#ff4d4d", "#ff944d", "#ffff66", "#66ff66", "#66ccff", "#cc66ff"]
SEARCHES = {
    "BFS": bfs,
    "A* (misplaced disks)": lambda state: astar(state, misplaced),
    "A* (pattern database)": astar,
}
METHODS = ["Recursion", *SEARCHES]
RULES = (
    "Rules:\n"
    "1. Move only ONE disk at a time\n"
    "2. Only TOP disk can be moved\n"
    "3. NO larger disk on smaller disk"
)


class HanoiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Towers of Hanoi")

        # The solver thread only puts messages on this queue. Every Tkinter call
        # and every change to the pegs happens on the main thread.
        self.messages = Queue()
        self.stop_event = threading.Event()
        self.speed = 0.4  # seconds per move

        self.build_widgets()
        self.reset()
        self.process_queue()

    def build_widgets(self):
        self.canvas = tk.Canvas(self.root, width=800, height=430, bg="#d9d9d9")
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        controls = tk.Frame(self.root)
        controls.pack(pady=5)
        tk.Label(controls, text=f"Disks ({MIN_DISKS}-{MAX_DISKS}):").pack(side=tk.LEFT)
        self.entry = tk.Entry(controls, width=5)
        self.entry.insert(0, str(DEFAULT_DISKS))
        self.entry.pack(side=tk.LEFT)
        self.method = tk.StringVar(value=METHODS[0])
        tk.OptionMenu(controls, self.method, *METHODS).pack(side=tk.LEFT, padx=5)
        tk.Button(controls, text="Algorithm", command=self.start_algorithm).pack(side=tk.LEFT)
        tk.Button(controls, text="Human Play", command=self.start_human).pack(side=tk.LEFT)
        tk.Button(controls, text="Reset", command=self.reset).pack(side=tk.LEFT)
        self.hint_button = tk.Button(controls, text="Hint", command=self.show_hint)
        self.hint_button.pack(side=tk.LEFT, padx=(15, 0))
        self.finish_button = tk.Button(controls, text="Finish for me", command=self.finish)
        self.finish_button.pack(side=tk.LEFT)

        self.status_label = tk.Label(self.root)
        self.status_label.pack()

        speed_frame = tk.Frame(self.root)
        speed_frame.pack()
        tk.Label(speed_frame, text="Seconds per move:").pack(side=tk.LEFT)
        self.speed_scale = tk.Scale(speed_frame, from_=1.0, to=0.01, resolution=0.01,
                                    orient=tk.HORIZONTAL, length=150,
                                    command=self.update_speed)
        self.speed_scale.set(self.speed)
        self.speed_scale.pack(side=tk.LEFT, padx=5)

        self.moves_label = tk.Label(self.root, fg="blue")
        self.moves_label.pack(pady=5)
        tk.Label(self.root, text=RULES, fg="blue").pack()

    # ---------- state ----------

    def update_speed(self, value):
        self.speed = float(value)

    def set_status(self, text, color="blue"):
        self.status_label.config(text=text, fg=color)

    def set_mode(self, mode):
        """Mode is "algorithm", "human" or None. AI help is for human mode only."""
        self.mode = mode
        help_state = tk.NORMAL if mode == "human" else tk.DISABLED
        self.hint_button.config(state=help_state)
        self.finish_button.config(state=help_state)

    def read_disk_count(self):
        """Read the disk entry, falling back or clamping when it is invalid."""
        try:
            count = int(self.entry.get())
        except ValueError:
            count = DEFAULT_DISKS
        count = max(MIN_DISKS, min(MAX_DISKS, count))
        self.entry.delete(0, tk.END)
        self.entry.insert(0, str(count))
        return count

    def reset(self):
        # Stop the current run. A new queue and event per run mean that a
        # leftover message from an old run can never reach the new board.
        self.stop_event.set()
        self.stop_event = threading.Event()
        self.messages = Queue()

        self.num_disks = self.read_disk_count()
        self.pegs = {"A": list(range(self.num_disks, 0, -1)), "B": [], "C": []}
        self.set_mode(None)
        self.selected_peg = None
        self.move_count = 0
        self.hints = 0
        self.set_status("")
        self.refresh()

    def apply_move(self, src, dest):
        self.pegs[dest].append(self.pegs[src].pop())
        self.move_count += 1

    def is_solved(self):
        return len(self.pegs["C"]) == self.num_disks

    # ---------- algorithm mode ----------

    def start_algorithm(self):
        self.reset()
        self.run_solver(self.method.get())

    def run_solver(self, method):
        """Solve from the current position on a background thread."""
        self.set_mode("algorithm")
        self.set_status(f"{method}: solving...")
        threading.Thread(target=self.solve, daemon=True,
                         args=(method, to_state(self.pegs), self.messages, self.stop_event)).start()

    def solve(self, method, state, messages, stop_event):
        """Worker thread: find the moves, then send them one at a time."""
        if method in SEARCHES:
            result = SEARCHES[method](state)
            moves = result.moves
            messages.put(("status", f"{method}: {len(moves)} moves found after exploring "
                                    f"{result.expanded:,} of {3 ** len(state):,} states"))
        else:
            moves = hanoi(len(state))  # always starts with every disk on A
        for move in moves:
            if stop_event.wait(self.speed):
                return
            messages.put(("move", move))

    def process_queue(self):
        """Main thread: apply what the solver has sent."""
        try:
            while True:
                kind, value = self.messages.get_nowait()
                if kind == "status":
                    self.set_status(value)
                    continue
                self.apply_move(*value)
                if self.is_solved():
                    self.set_mode(None)
                    self.set_status("Solved! Click Reset to play again.", "green")
                self.refresh()
        except Empty:
            pass
        self.root.after(10, self.process_queue)

    # ---------- human mode ----------

    def start_human(self):
        self.reset()
        self.set_mode("human")
        self.set_status("Click a column to pick up its top disk", "green")

    def show_hint(self):
        """Use A* to find the best next move from the current position."""
        moves = astar(to_state(self.pegs)).moves
        src, dest = moves[0]
        self.hints += 1
        self.set_status(f"Hint: move disk {self.pegs[src][-1]} from {src} to {dest} "
                        f"({len(moves)} moves left at best)")

    def finish(self):
        """Let A* complete the puzzle from wherever the player is."""
        self.selected_peg = None
        self.refresh()
        self.run_solver("A* (pattern database)")

    def on_canvas_click(self, event):
        if self.mode != "human":
            return
        peg = next((p for p, x in PEG_X.items() if abs(event.x - x) < 95), None)
        if peg is None:
            return

        if self.selected_peg is None:
            if self.pegs[peg]:
                self.selected_peg = peg
                self.set_status(f"Selected disk {self.pegs[peg][-1]} from column {peg}")
            else:
                self.set_status("Empty column! Select another.", "red")
        elif self.selected_peg == peg:
            self.selected_peg = None
            self.set_status("Deselected.")
        else:
            self.attempt_move(self.selected_peg, peg)
            self.selected_peg = None
        self.refresh()

    def attempt_move(self, src, dest):
        disk = self.pegs[src][-1]
        if not is_legal(self.pegs, src, dest):
            self.set_status(f"Invalid! Disk {disk} is larger than disk {self.pegs[dest][-1]}", "red")
            return
        self.apply_move(src, dest)
        if self.is_solved():
            self.set_mode(None)
            self.set_status(f"YOU WIN! Moves: {self.move_count} "
                            f"(Optimal: {optimal_moves(self.num_disks)}, "
                            f"hints used: {self.hints})", "green")
        else:
            self.set_status(f"Moved disk {disk} to column {dest}", "green")

    # ---------- drawing ----------

    def refresh(self):
        self.moves_label.config(
            text=f"Moves: {self.move_count} | Optimal: {optimal_moves(self.num_disks)}")
        self.canvas.delete("all")
        self.canvas.create_polygon(80, 350, 720, 350, 680, 400, 120, 400,
                                   fill="#8B4513", outline="black")
        for peg, x in PEG_X.items():
            self.draw_rod(x, peg)
            for level, disk in enumerate(self.pegs[peg]):
                is_top = level == len(self.pegs[peg]) - 1
                self.draw_disk(x, 330 - level * 22, disk,
                               selected=is_top and peg == self.selected_peg)

    def draw_rod(self, x, label):
        self.canvas.create_oval(x - 10, 330, x + 10, 350, fill="#555", outline="")
        self.canvas.create_rectangle(x - 6, 100, x + 6, 350, fill="#aaaaaa", outline="black")
        self.canvas.create_oval(x - 6, 90, x + 6, 110, fill="#cccccc", outline="black")
        self.canvas.create_text(x, 75, text=f"Column {label}", font=("Arial", 12, "bold"))

    def draw_disk(self, x, y, disk, selected=False):
        # Shrink the size step for tall stacks so neighbouring disks never overlap.
        width = 20 + disk * min(15, 75 / self.num_disks)
        style = {"fill": COLORS[(disk - 1) % len(COLORS)],
                 "outline": "#0033cc" if selected else "black",
                 "width": 3 if selected else 1}
        self.canvas.create_oval(x - width, y - 8, x + width, y + 8, **style)
        self.canvas.create_rectangle(x - width, y, x + width, y + 12, **style)
        self.canvas.create_oval(x - width, y + 10, x + width, y + 20, **style)
        self.canvas.create_text(x, y + 6, text=str(disk), fill="black")


if __name__ == "__main__":
    root = tk.Tk()
    app = HanoiApp(root)
    root.mainloop()
    app.stop_event.set()  # window closed: let the solver thread finish
