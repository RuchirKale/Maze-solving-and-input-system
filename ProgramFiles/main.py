
import tkinter as tk
from tkinter import ttk
from collections import deque
import random

# =====================================================
# MAZE INTELLIGENCE SYSTEM
# PROTOTYPE 3 - BINARY MAZE PIPELINE
# =====================================================

# ---------------- CONFIGURATION ----------------

ROWS = 21
COLS = 31

CELL_SIZE = 25

START = (1, 1)
END = (ROWS - 2, COLS - 2)

# BINARY REPRESENTATION
# 1 = WALL
# 0 = FLOOR

# ---------------- COLORS ----------------

BG = "#101820"
WALL_COLOR = "#344454"
OPEN_COLOR = "#F0F3F5"
PATH_COLOR = "#20B8A0"
EXPLORED_COLOR = "#B8D8F0"
START_COLOR = "#35B86B"
END_COLOR = "#E45B5B"
GRID_COLOR = "#D0D5DA"


# =====================================================
# 1. MAZE GENERATION
# RANDOMIZED DEPTH FIRST SEARCH
# =====================================================

def generate_maze():

    # Initially everything is a wall
    maze = [
        [1 for _ in range(COLS)]
        for _ in range(ROWS)
    ]

    stack = [START]

    maze[START[0]][START[1]] = 0

    while stack:

        r, c = stack[-1]

        directions = [
            (0, 2),
            (0, -2),
            (2, 0),
            (-2, 0)
        ]

        random.shuffle(directions)

        neighbors = []

        for dr, dc in directions:

            nr = r + dr
            nc = c + dc

            if (
                1 <= nr < ROWS - 1
                and 1 <= nc < COLS - 1
                and maze[nr][nc] == 1
            ):

                neighbors.append((nr, nc, dr, dc))

        if neighbors:

            nr, nc, dr, dc = neighbors[0]

            # Open the wall between current and next cell
            maze[r + dr // 2][c + dc // 2] = 0

            # Open the next cell
            maze[nr][nc] = 0

            stack.append((nr, nc))

        else:

            stack.pop()

    return maze


# =====================================================
# 2. BINARY DATA PROCESSING
# =====================================================

def process_maze(raw_data):

    if not raw_data:
        raise ValueError("Maze input is empty.")

    width = len(raw_data[0])

    if width == 0:
        raise ValueError("Maze rows cannot be empty.")

    processed = []

    for row in raw_data:

        if len(row) != width:
            raise ValueError("Inconsistent maze dimensions.")

        processed_row = []

        for cell in row:

            if cell not in (0, 1):
                raise ValueError(
                    "Invalid binary input. Only 0 and 1 allowed."
                )

            processed_row.append(int(cell))

        processed.append(processed_row)

    return processed


# =====================================================
# 3. MAZE VALIDATION
# =====================================================

def validate_maze(maze, start, end):

    rows = len(maze)
    cols = len(maze[0])

    for position in (start, end):

        r, c = position

        if not (0 <= r < rows and 0 <= c < cols):
            raise ValueError(
                f"Position {position} is outside the maze."
            )

        if maze[r][c] != 0:
            raise ValueError(
                f"Position {position} must be a floor cell."
            )

    return True


# =====================================================
# 4. PATHFINDING - BREADTH FIRST SEARCH
# =====================================================

def solve_maze(maze, start, end):

    rows = len(maze)
    cols = len(maze[0])

    queue = deque([start])

    visited = {start}
    parent = {}

    directions = [
        (0, 1),    # Right
        (1, 0),    # Down
        (0, -1),   # Left
        (-1, 0)    # Up
    ]

    while queue:

        current = queue.popleft()

        if current == end:

            path = []
            node = end

            while node != start:

                path.append(node)
                node = parent[node]

            path.append(start)

            return path[::-1], visited

        r, c = current

        for dr, dc in directions:

            nr = r + dr
            nc = c + dc

            nxt = (nr, nc)

            if (
                0 <= nr < rows
                and 0 <= nc < cols
                and maze[nr][nc] == 0
                and nxt not in visited
            ):

                visited.add(nxt)
                parent[nxt] = current

                queue.append(nxt)

    return None, visited


# =====================================================
# 5. PATH VALIDATION
# =====================================================

def validate_path(maze, path, start, end):

    if not path:
        return False

    if path[0] != start or path[-1] != end:
        return False

    rows = len(maze)
    cols = len(maze[0])

    for r, c in path:

        if not (0 <= r < rows and 0 <= c < cols):
            return False

        if maze[r][c] != 0:
            return False

    for i in range(len(path) - 1):

        r1, c1 = path[i]
        r2, c2 = path[i + 1]

        distance = abs(r1 - r2) + abs(c1 - c2)

        if distance != 1:
            return False

    return True


# =====================================================
# 6. TKINTER APPLICATION
# =====================================================

class MazeApp:

    def __init__(self, root):

        self.root = root

        self.root.title("Maze Intelligence System")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self.raw_maze = None
        self.binary_maze = None

        self.path = []
        self.visited = set()

        self.animation_index = 0
        self.animation_job = None

        # ---------------- HEADER ----------------

        tk.Label(
            root,
            text="MAZE INTELLIGENCE SYSTEM",
            font=("Segoe UI", 20, "bold"),
            bg=BG,
            fg="white"
        ).pack(pady=(18, 4))

        tk.Label(
            root,
            text="Binary Input | BFS Pathfinding",
            font=("Segoe UI", 10),
            bg=BG,
            fg="#9AAFC0"
        ).pack(pady=(0, 15))

        # ---------------- CANVAS ----------------

        self.canvas = tk.Canvas(
            root,
            width=COLS * CELL_SIZE,
            height=ROWS * CELL_SIZE,
            bg=OPEN_COLOR,
            highlightthickness=0
        )

        self.canvas.pack(padx=15, pady=5)

        # ---------------- CONTROLS ----------------

        controls = tk.Frame(root, bg=BG)
        controls.pack(pady=14)

        ttk.Button(
            controls,
            text="Generate Maze",
            command=self.generate
        ).pack(side="left", padx=6)

        ttk.Button(
            controls,
            text="Process & Solve",
            command=self.solve
        ).pack(side="left", padx=6)

        ttk.Button(
            controls,
            text="Reset",
            command=self.reset
        ).pack(side="left", padx=6)

        # ---------------- STATUS ----------------

        self.status = tk.Label(
            root,
            text="Initializing system...",
            font=("Segoe UI", 10),
            bg=BG,
            fg="white"
        )

        self.status.pack(pady=5)

        self.stats = tk.Label(
            root,
            text="",
            font=("Consolas", 10),
            bg=BG,
            fg="#9AAFC0"
        )

        self.stats.pack(pady=(0, 15))

        # Generate initial maze
        self.generate()

    # =================================================
    # 7. MAZE GENERATION AND BINARY PROCESSING
    # =================================================

    def generate(self):

        self.stop_animation()

        # Step 1: Generate maze
        self.raw_maze = generate_maze()

        # Step 2: Process binary data
        self.binary_maze = process_maze(self.raw_maze)

        # Step 3: Validate
        validate_maze(
            self.binary_maze,
            START,
            END
        )

        # Clear previous solution
        self.path = []
        self.visited = set()

        # Step 4: Render processed binary matrix
        self.draw_maze()

        self.status.config(
            text="Binary maze generated and processed.",
            fg=START_COLOR
        )

        self.stats.config(
            text=(
                f"Dimensions: {ROWS} x {COLS}"
                f" | Binary input validated"
            )
        )

    # =================================================
    # 8. MAZE VISUALIZATION
    # =================================================

    def draw_maze(self, current_path=None):

        self.canvas.delete("all")

        if current_path is None:
            current_path = []

        path_set = set(current_path)

        for r in range(ROWS):

            for c in range(COLS):

                x1 = c * CELL_SIZE
                y1 = r * CELL_SIZE

                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE

                position = (r, c)

                # Determine cell appearance

                if position == START:
                    color = START_COLOR

                elif position == END:
                    color = END_COLOR

                elif position in path_set:
                    color = PATH_COLOR

                elif position in self.visited:
                    color = EXPLORED_COLOR

                elif self.binary_maze[r][c] == 1:
                    color = WALL_COLOR

                else:
                    color = OPEN_COLOR

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color,
                    outline=GRID_COLOR,
                    width=1
                )

                # Start marker

                if position == START:

                    self.canvas.create_text(
                        x1 + CELL_SIZE / 2,
                        y1 + CELL_SIZE / 2,
                        text="S",
                        fill="white",
                        font=("Arial", 9, "bold")
                    )

                # End marker

                elif position == END:

                    self.canvas.create_text(
                        x1 + CELL_SIZE / 2,
                        y1 + CELL_SIZE / 2,
                        text="E",
                        fill="white",
                        font=("Arial", 9, "bold")
                    )

    # =================================================
    # 9. SOLVE MAZE
    # =================================================

    def solve(self):

        self.stop_animation()

        self.path = []
        self.visited = set()

        try:

            validate_maze(
                self.binary_maze,
                START,
                END
            )

        except ValueError as error:

            self.status.config(
                text=str(error),
                fg=END_COLOR
            )

            return

        # BFS receives the processed binary matrix
        self.path, self.visited = solve_maze(
            self.binary_maze,
            START,
            END
        )

        if not self.path:

            self.draw_maze()

            self.status.config(
                text="No valid path found!",
                fg=END_COLOR
            )

            self.stats.config(
                text=f"Explored: {len(self.visited)} cells"
            )

            return

        # Validate solution

        valid = validate_path(
            self.binary_maze,
            self.path,
            START,
            END
        )

        if valid:

            self.status.config(
                text="Path found! Animating solution...",
                fg=START_COLOR
            )

            self.stats.config(
                text=(
                    f"Path length: {len(self.path) - 1} steps"
                    f" | Explored: {len(self.visited)} cells"
                    f" | Validation: PASSED"
                )
            )

            self.animation_index = 0

            self.animate_path()

        else:

            self.status.config(
                text="Path validation failed!",
                fg=END_COLOR
            )

    # =================================================
    # 10. PATH ANIMATION
    # =================================================

    def animate_path(self):

        if self.animation_index >= len(self.path):

            self.draw_maze(self.path)

            self.status.config(
                text="Maze solved successfully!",
                fg=START_COLOR
            )

            self.animation_job = None

            return

        self.animation_index += 1

        current_path = self.path[:self.animation_index]

        self.draw_maze(current_path)

        self.animation_job = self.root.after(
            20,
            self.animate_path
        )

    # =================================================
    # 11. STOP ANIMATION
    # =================================================

    def stop_animation(self):

        if self.animation_job is not None:

            self.root.after_cancel(self.animation_job)

            self.animation_job = None

    # =================================================
    # 12. RESET
    # =================================================

    def reset(self):

        self.stop_animation()

        self.path = []
        self.visited = set()

        self.draw_maze()

        self.status.config(
            text="Maze reset. Ready for processing.",
            fg="white"
        )

        self.stats.config(
            text=f"Dimensions: {ROWS} x {COLS}"
        )


# =====================================================
# 13. MAIN EXECUTION
# =====================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = MazeApp(root)

    root.mainloop()
