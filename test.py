import pytest

from maze import *

SPANNING_VISUAL = '''
┌─┬───┐
│ └─╴ │
└─────┘
'''.lstrip()


@pytest.fixture
def spanning_tree_maze():
    return Maze(grid=[
        [0, 0, 1],
        [2, 1, 3],
    ])


@pytest.fixture
def cyclic_maze():
    return Maze(grid=[
        [0, 1],
        [2, 2],
        [2, 3],
    ])


@pytest.fixture
def disconnected_maze():
    return Maze(grid=[
        [0, 0],
    ])


@pytest.fixture
def random_maze():
    return Maze(5, 5)


def test_render_maze(spanning_tree_maze):
    assert str(spanning_tree_maze) == SPANNING_VISUAL


def test_is_spanning_tree(spanning_tree_maze, cyclic_maze, disconnected_maze):
    assert spanning_tree_maze.is_spanning_tree()
    assert not cyclic_maze.is_spanning_tree()
    assert not disconnected_maze.is_spanning_tree()


def test_generate_maze(random_maze):
    assert random_maze.is_spanning_tree()


def test_generate_dead_end():
    import pdb; pdb.set_trace()
    maze = Maze(10, 1)
    assert maze.is_spanning_tree()
