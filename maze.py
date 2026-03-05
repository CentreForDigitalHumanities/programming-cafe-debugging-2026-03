from random import choice
from dataclasses import dataclass

# bit field masks
LEFT_OPEN = 1
TOP_OPEN = 2
UNSET = 4
IN_PROGRESS = 8


@dataclass
class Waypoint:
    """ Coordinate in a maze grid. """
    row: int
    col: int


def make_grid(width, height):
    grid = []
    for row in range(height):
        grid.append([UNSET] * width)
    return grid


class Maze:
    """ Representation of a maze with grid and methods. """
    def __init__(self, width=1, height=1, grid=None, generate=True):
        if grid:
            given_height = len(grid)
            width = len(grid[0]) if given_height else width
            height = max(given_height, 1)
        self.height = height
        self.width = width
        self.grid = make_grid(width, height)
        if grid:
            for row, cells in enumerate(grid):
                for col, cell in enumerate(cells):
                    self.grid[row][col] = cell
        elif generate:
            self._generate()

    def _generate(self):
        """ Internal method for generating a maze using Wilson's algorithm. """
        # Top left cell is added to the maze as open.
        import pdb; pdb.set_trace()
        self.grid[0][0] = 0
        for row in range(self.height):
            for col in range (self.width):
                if not (self.grid[row][col] & UNSET):
                    continue
                path = []
                previous = None
                current = Waypoint(row, col)
                while True:
                    path.append(current)
                    self.grid[current.row][current.col] |= IN_PROGRESS
                    next_ = choice(list(self._adjacent(current, previous)))
                    if self.grid[next_.row][next_.col] & IN_PROGRESS:
                        self._remove_cycle(path, next_)
                    else:
                        self._connect(current, next_)
                    if not (self.grid[next_.row][next_.col] & UNSET):
                        self._add_to_maze(path)
                        break
                    previous, current = current, next_

    def _adjacent(self, position, disregard):
        """ Internal method to find cells adjacent to position.

        Omits positions if they coincide with the waypoint disregard.
        """
        candidates = []
        if position.row > 0:
            candidates.append(Waypoint(position.row - 1, position.col))
        if position.row < self.height - 1:
            candidates.append(Waypoint(position.row + 1, position.col))
        if position.col > 0:
            candidates.append(Waypoint(position.row, position.col - 1))
        if position.col < self.width - 1:
            candidates.append(Waypoint(position.row, position.col + 1))
        return filter(lambda w: w != disregard, candidates)

    def _remove_cycle(self, path, root):
        """ Internal helper for the _generate method. """
        tip = path.pop()
        while tip != root:
            self.grid[tip.row][tip.col] &= ~IN_PROGRESS
            stump = path[-1]
            self._disconnect(tip, stump)
            tip = path.pop() # == stump

    def _connect(self, cell1, cell2):
        """ Mark adjacent cells as having an open path between them. """
        if cell1.row == cell2.row:
            if cell1.col == cell2.col + 1:
                self.grid[cell1.row][cell1.col] |= LEFT_OPEN
            elif cell1.col == cell2.col - 1:
                self.grid[cell2.row][cell2.col] |= LEFT_OPEN
        elif cell1.col == cell2.col:
            if cell1.row == cell2.row + 1:
                self.grid[cell1.row][cell1.col] |= TOP_OPEN
            elif cell1.row == cell2.row - 1:
                self.grid[cell2.row][cell2.col] |= TOP_OPEN

    def _disconnect(self, cell1, cell2):
        """ Mark adjacent cells as having a wall between them. """
        if cell1.row == cell2.row:
            if cell1.col == cell2.col + 1:
                self.grid[cell1.row][cell1.col] &= ~LEFT_OPEN
            elif cell1.col == cell2.col - 1:
                self.grid[cell2.row][cell2.col] &= ~LEFT_OPEN
        elif cell1.col == cell2.col:
            if cell1.row == cell2.row + 1:
                self.grid[cell1.row][cell1.col] &= ~TOP_OPEN
            elif cell1.row == cell2.row - 1:
                self.grid[cell2.row][cell2.col] &= ~TOP_OPEN

    def is_connected(self, cell1, cell2):
        """ Are cell1 and cell2 adjacent with no wall between them?

        cell1 and cell2 should be provided as Waypoints. Returns a boolean.
        """
        if cell1 == cell2:
            return True
        if cell1.row == cell2.row:
            if cell1.col == cell2.col + 1:
                return self.grid[cell1.row][cell1.col] & LEFT_OPEN
            elif cell1.col == cell2.col - 1:
                return self.grid[cell2.row][cell2.col] & LEFT_OPEN
        elif cell1.col == cell2.col:
            if cell1.row == cell2.row + 1:
                return self.grid[cell1.row][cell1.col] & TOP_OPEN
            elif cell1.row == cell2.row - 1:
                return self.grid[cell2.row][cell2.col] & TOP_OPEN
        return False

    def _add_to_maze(self, path):
        """ Internal helper for the _generate method. """
        while path:
            cell = path.pop()
            self.grid[cell.row][cell.col] &= ~(UNSET | IN_PROGRESS)

    def generate(self):
        """ Randomly fill the grid such that the paths form a spanning tree.

        Uses Wilson's method to ensure that every possible spanning tree is
        equally likely.
        """
        self.grid = make_grid(self.width, self.height)
        self._generate()
        return self

    def is_spanning_tree(self):
        """ Check whether the maze is a spanning tree.

        In a spanning tree, every cell is connected to every other cell, without
        any cycles.
        """
        root = Waypoint(0, 0)
        marks = make_grid(self.width, self.height)
        if not self._check_subtree(root, None, marks):
            return False
        return all(not any(cell == UNSET for cell in row) for row in marks)

    def _check_subtree(self, stem, root, marks):
        """ Recursive internal helper of the is_spanning_tree method. """
        if marks[stem.row][stem.col] == 0:
            return False
        marks[stem.row][stem.col] = 0
        for neighbor in self.neighbors(stem, root):
            if not self._check_subtree(neighbor, stem, marks):
                return False
        return True

    def neighbors(self, position, disregard=None):
        """ Find the cells adjacent to position that are not separated by walls.

        Optionally, provide a cell that should be excluded from the returned
        neighbors. position and disregard should be provided as Waypoints. The
        neighbors are returned as a generator of neighbors.
        """
        candidates = self._adjacent(position, disregard)
        return filter(lambda w: self.is_connected(w, position), candidates)

    def __str__(self):
        """ Render the maze using box drawing Unicode symbols. """
        visual = '┌─'
        for cell in self.grid[0][1:]:
            visual += '──' if cell & LEFT_OPEN else '┬─'
        visual += '┐\n'
        for row, cells in enumerate(self.grid[1:], 1):
            visual += '│ ' if cells[0] & TOP_OPEN else '├─'
            for col, cell in enumerate(cells[1:], 1):
                if self.grid[row-1][col] & LEFT_OPEN:
                    if self.grid[row][col-1] & TOP_OPEN:
                        if cell & LEFT_OPEN:
                            visual += '  ' if cell & TOP_OPEN else '╶─'
                        else:
                            visual += '╷ ' if cell & TOP_OPEN else '┌─'
                    else:
                        if cell & LEFT_OPEN:
                            visual += '╴ ' if cell & TOP_OPEN else '──'
                        else:
                            visual += '┐ ' if cell & TOP_OPEN else '┬─'
                else:
                    if self.grid[row][col-1] & TOP_OPEN:
                        if cell & LEFT_OPEN:
                            visual += '╵ ' if cell & TOP_OPEN else '└─'
                        else:
                            visual += '│ ' if cell & TOP_OPEN else '├─'
                    else:
                        if cell & LEFT_OPEN:
                            visual += '┘ ' if cell & TOP_OPEN else '┴─'
                        else:
                            visual += '┤ ' if cell & TOP_OPEN else '┼─'
            visual += '│\n' if cells[-1] & TOP_OPEN else '┤\n'
        visual += '└─'
        for cell in self.grid[-1][1:]:
            visual += '──' if cell & LEFT_OPEN else '┴─'
        visual += '┘\n'
        return visual
