from tkinter import Tk, BOTH, Canvas
import time
import random


class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y


class Line:
    def __init__(self, point1, point2):
        self.point1 = point1
        self.point2 = point2

    def draw(self, canvas, fill_color):
        canvas.create_line(
            self.point1.x,
            self.point1.y,
            self.point2.x,
            self.point2.y,
            fill=fill_color,
            width=2,
        )


class Window:
    def __init__(self, width, height):
        self.__root = Tk()
        self.__root.title("Maze")
        self.__root.geometry(f"{width}x{height}")

        self.__canvas = Canvas(
            self.__root,
            width=width,
            height=height,
            bg="#d9d9d9",
        )
        self.__canvas.pack(fill=BOTH, expand=True)

        self.__running = False
        self.__root.protocol("WM_DELETE_WINDOW", self.close)

    def redraw(self):
        self.__root.update_idletasks()
        self.__root.update()

    def draw_line(self, line, fill_color):
        line.draw(self.__canvas, fill_color)

    def wait_for_close(self):
        self.__running = True
        while self.__running:
            self.redraw()

    def close(self):
        self.__running = False


class Cell:
    def __init__(self, win=None):
        self.has_left_wall = True
        self.has_right_wall = True
        self.has_top_wall = True
        self.has_bottom_wall = True
        self.visited = False

        self.__x1 = -1.0
        self.__x2 = -1.0
        self.__y1 = -1.0
        self.__y2 = -1.0

        self.__win = win

    def draw(self, x1, y1, x2, y2):
        self.__x1 = x1
        self.__y1 = y1
        self.__x2 = x2
        self.__y2 = y2

        if self.__win is None:
            return

        bg_color = "#d9d9d9"

        self.__win.draw_line(
            Line(Point(x1, y1), Point(x1, y2)),
            "black" if self.has_left_wall else bg_color,
        )
        self.__win.draw_line(
            Line(Point(x1, y1), Point(x2, y1)),
            "black" if self.has_top_wall else bg_color,
        )
        self.__win.draw_line(
            Line(Point(x2, y1), Point(x2, y2)),
            "black" if self.has_right_wall else bg_color,
        )
        self.__win.draw_line(
            Line(Point(x1, y2), Point(x2, y2)),
            "black" if self.has_bottom_wall else bg_color,
        )

    def draw_move(self, to_cell: "Cell", undo: bool = False) -> None:
        if self.__win is None:
            return

        fill_color = "gray" if undo else "red"

        from_center_x = (self.__x1 + self.__x2) / 2
        from_center_y = (self.__y1 + self.__y2) / 2

        to_center_x = (to_cell.__x1 + to_cell.__x2) / 2
        to_center_y = (to_cell.__y1 + to_cell.__y2) / 2

        self.__win.draw_line(
            Line(
                Point(from_center_x, from_center_y),
                Point(to_center_x, to_center_y),
            ),
            fill_color,
        )


class Maze:
    def __init__(
        self,
        x1: int,
        y1: int,
        num_rows: int,
        num_cols: int,
        cell_size_x: float,
        cell_size_y: float,
        win=None,
        seed=None,
    ) -> None:
        self.__x1 = x1
        self.__y1 = y1
        self.__num_rows = num_rows
        self.__num_cols = num_cols
        self.__cell_size_x = cell_size_x
        self.__cell_size_y = cell_size_y
        self.__win = win
        self.__cells = []

        if seed is not None:
            random.seed(seed)

        self.__create_cells()
        self.__break_entrance_and_exit()
        self.__break_walls_r(0, 0)
        self.__reset_cells_visited()

    def __reset_cells_visited(self):
        for i in range(self.__num_cols):
            for j in range(self.__num_rows):
                self.__cells[i][j].visited = False

    def __create_cells(self):
        for i in range(self.__num_cols):
            self.__cells.append([])
            for j in range(self.__num_rows):
                self.__cells[i].append(Cell(self.__win))
                self.__draw_cell(i, j)

    def __draw_cell(self, i, j):
        x1 = self.__x1 + i * self.__cell_size_x
        y1 = self.__y1 + j * self.__cell_size_y
        x2 = x1 + self.__cell_size_x
        y2 = y1 + self.__cell_size_y

        self.__cells[i][j].draw(x1, y1, x2, y2)
        self.__animate()

    def __animate(self):
        if self.__win is None:
            return
        self.__win.redraw()
        time.sleep(0.05)

    def __break_entrance_and_exit(self):
        self.__cells[0][0].has_top_wall = False
        self.__draw_cell(0, 0)

        self.__cells[self.__num_cols - 1][self.__num_rows - 1].has_bottom_wall = False
        self.__draw_cell(self.__num_cols - 1, self.__num_rows - 1)

    def __break_walls_r(self, i, j):
        self.__cells[i][j].visited = True

        while True:
            possible_directions = []

            # left
            if i > 0 and not self.__cells[i - 1][j].visited:
                possible_directions.append((i - 1, j))

            # right
            if i < self.__num_cols - 1 and not self.__cells[i + 1][j].visited:
                possible_directions.append((i + 1, j))

            # up
            if j > 0 and not self.__cells[i][j - 1].visited:
                possible_directions.append((i, j - 1))

            # down
            if j < self.__num_rows - 1 and not self.__cells[i][j + 1].visited:
                possible_directions.append((i, j + 1))

            if len(possible_directions) == 0:
                self.__draw_cell(i, j)
                return

            next_i, next_j = random.choice(possible_directions)

            if next_i == i - 1:
                self.__cells[i][j].has_left_wall = False
                self.__cells[next_i][next_j].has_right_wall = False
            elif next_i == i + 1:
                self.__cells[i][j].has_right_wall = False
                self.__cells[next_i][next_j].has_left_wall = False
            elif next_j == j - 1:
                self.__cells[i][j].has_top_wall = False
                self.__cells[next_i][next_j].has_bottom_wall = False
            elif next_j == j + 1:
                self.__cells[i][j].has_bottom_wall = False
                self.__cells[next_i][next_j].has_top_wall = False

            self.__draw_cell(i, j)
            self.__draw_cell(next_i, next_j)

            self.__break_walls_r(next_i, next_j)
    
    def solve(self):
        return self.__solve_r(0, 0)

    def __solve_r(self, i, j):
        self.__animate()
        self.__cells[i][j].visited = True

        if i == self.__num_cols - 1 and j == self.__num_rows - 1:
            return True

        # left
        if i > 0:
            left_cell = self.__cells[i - 1][j]
            if (
                not left_cell.visited
                and not self.__cells[i][j].has_left_wall
            ):
                self.__cells[i][j].draw_move(left_cell)
                if self.__solve_r(i - 1, j):
                    return True
                self.__cells[i][j].draw_move(left_cell, undo=True)

        # right
        if i < self.__num_cols - 1:
            right_cell = self.__cells[i + 1][j]
            if (
                not right_cell.visited
                and not self.__cells[i][j].has_right_wall
            ):
                self.__cells[i][j].draw_move(right_cell)
                if self.__solve_r(i + 1, j):
                    return True
                self.__cells[i][j].draw_move(right_cell, undo=True)

        # up
        if j > 0:
            top_cell = self.__cells[i][j - 1]
            if (
                not top_cell.visited
                and not self.__cells[i][j].has_top_wall
            ):
                self.__cells[i][j].draw_move(top_cell)
                if self.__solve_r(i, j - 1):
                    return True
                self.__cells[i][j].draw_move(top_cell, undo=True)

        # down
        if j < self.__num_rows - 1:
            bottom_cell = self.__cells[i][j + 1]
            if (
                not bottom_cell.visited
                and not self.__cells[i][j].has_bottom_wall
            ):
                self.__cells[i][j].draw_move(bottom_cell)
                if self.__solve_r(i, j + 1):
                    return True
                self.__cells[i][j].draw_move(bottom_cell, undo=True)

        return False