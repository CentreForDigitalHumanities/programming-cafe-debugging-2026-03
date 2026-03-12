# Programming cafe: maze debugging demo

This project contains the presentation materials for the debugging demonstration that was given during the [March 2026 edition][debug-session] of the [Programming Café][progcafe] at Utrecht University. The main parts of interest in brief (more details below):

- [maze.py](maze.py) is a Python program that can generate mazes and do a few related computations. It was specifically written in order to have a nontrivial, but still relatively simple program with bugs.
- [presentation.md](presentation.md) contains the slides that were presented briefly before the debugging demonstration started.
- [test.py](test.py) contains tests that were written before and during debugging.

[debug-session]: https://www.uu.nl/en/events/programming-cafe-5-march-2026
[progcafe]: https://www.uu.nl/en/research/research-data-management/workshops/programming-cafe-0

To wet your appetite, here is an example of a maze that the program may print:

```
┌─────┬─┬─────────┬─┐
├───╴ ╵ │ ╷ ╷ ╶─┐ ╵ │
│ ╷ ┌───┴─┴─┘ ┌─┴─╴ │
│ └─┘ ╶─┬─┐ ╷ └─┬─╴ │
├─╴ ┌───┘ └─┴─┐ └─┐ │
│ ╶─┼─────╴ ╷ ├─┐ │ │
├───┼─┐ ╶───┤ │ ├─┤ │
├─╴ │ ├─┐ ╷ └─┤ ╵ │ │
│ ╷ ╵ │ └─┘ ┌─┘ ╷ │ │
│ └───┘ ╶─┐ ╵ ╷ │ ╵ │
└─────────┴───┴─┴───┘
```


## About the program

`maze.py` is a standalone Python module with no dependencies other than the Python standard library. To interact with the code, run `python` from the directory that contains the module and then import the module's contents:

``` python-console
>>> from maze import *
```

The main export is the `Maze` class. To generate a maze with a certain width and height, instantiate this class with the desired dimensions:

``` python-console
>>> maze = Maze(10, 10)
```

The maze is generated using [Wilson's algorithm][wilson-wiki]. This algorithm always creates a *spanning tree*, which means that for any two points on the grid, there is exactly one route that connects them. It does this in such a way that every possible spanning tree is equally likely to be generated. Mike Bostock made a very nice [visualization][bostock] of this algorithm, and also clarified how it works, in his wonderful web article *Visualizing Algorithms*.

[wilson-wiki]: https://en.wikipedia.org/wiki/Maze_generation_algorithm#Wilson's_algorithm
[bostock]: https://bost.ocks.org/mike/algorithms/#wilsons

Mazes have a method that you can call to verify that it is indeed a spanning tree:

``` python-console
>>> maze.is_spanning_tree()
True
```

Mazes also have a `__str__` method that renders the maze using Unicode block elements:

``` python-console
>>> print(maze)
┌─────┬─┬─────────┬─┐
├───╴ ╵ │ ╷ ╷ ╶─┐ ╵ │
│ ╷ ┌───┴─┴─┘ ┌─┴─╴ │
│ └─┘ ╶─┬─┐ ╷ └─┬─╴ │
├─╴ ┌───┘ └─┴─┐ └─┐ │
│ ╶─┼─────╴ ╷ ├─┐ │ │
├───┼─┐ ╶───┤ │ ├─┤ │
├─╴ │ ├─┐ ╷ └─┤ ╵ │ │
│ ╷ ╵ │ └─┘ ┌─┘ ╷ │ │
│ └───┘ ╶─┐ ╵ ╷ │ ╵ │
└─────────┴───┴─┴───┘
```

Internally, the generated maze is encoded as a two-dimensional grid of integers. If you pretty-print it, a 10-by-10 maze might for example look like this (the numbers below correspond to the rendered maze above):

``` python-console
>>> from pprint import pp
>>> pp(maze.grid)
[[0, 1, 1, 0, 0, 1, 1, 1, 1, 0],
 [0, 1, 3, 3, 2, 2, 2, 1, 2, 3],
 [2, 2, 0, 1, 1, 1, 3, 0, 1, 3],
 [2, 1, 3, 1, 0, 2, 2, 1, 0, 3],
 [0, 3, 0, 1, 3, 1, 1, 2, 1, 2],
 [2, 1, 0, 1, 1, 3, 2, 0, 2, 2],
 [0, 1, 0, 2, 1, 1, 2, 2, 0, 2],
 [0, 3, 2, 0, 2, 2, 1, 2, 3, 2],
 [2, 2, 3, 2, 1, 3, 0, 3, 2, 2],
 [2, 1, 1, 3, 1, 2, 3, 2, 2, 3]]
```

In this internal representation, the integers are used as [bit fields][bitfield]. The least significant bit or 1-bit indicates whether the corresponding grid point is open to its left (`1`) or closed (`0`). The 2-bit indicates whether it is open to its top (`1`) or closed (`0`). Combining these two bits, we get `0` for a cell that has walls to the left and top, `1` for a cell that only has a wall on top, `2` for a cell that only has a wall to its left, and `3` for a cell that is both open to the left and to the top.

[bitfield]: https://en.wikipedia.org/wiki/Bit_field

The cells in the top row are always `0` or `1`, because they cannot be open to the top, and the cells in the leftmost column are always `0` or `2`, because they cannot be open to the left. The top left corner is always `0`. Otherwise, all cells can take on all four values in principle.

We do not need to encode whether a cell is open to its right or bottom, because the cell to its right or bottom already contains this information. Cells in the rightmost column are never open to the right and cells in the bottom row are never open to the bottom.

The 4-bit and the 8-bit are still used for other purposes, but only during maze generation. For details, refer to the source code.


## Running the tests

The tests depend on [pytest][pytest]. You can for example install this using `pip install pytest`. Run the tests by calling `pytest test.py`.

[pytest]: https://docs.pytest.org/en/stable/

## How code and git history evolved

I (@jgonggrijp) knew that I would need broken code in order to demonstrate debugging during the programming cafe. Ideally, the program would have to be small and should not depend on third-party libraries, so that the code would be familiar enough to a wide audience. At the same time, I wanted to give a realistic impression of how I approach bugs when I first encounter them, so I needed *real* bugs that I was not already aware of before the demonstration. For these reasons, I decided to write a new, small but nontrivial program from scratch. I knew that nontrivial code is always broken when it is first written, so I only needed to not test it too much before the demonstration.

The code as I originally wrote it, together with the first few tests, can be found at the [demo-start][demostart] tag. I did run the tests before the demonstration, but only to eliminate trivial bugs such as syntax errors. Those were already fixed at the demo-start tag. At this point, I did notice that there were more serious bugs, but did not spend much attention to them.

[demostart]: https://github.com/CentreForDigitalHumanities/programming-cafe-debugging-2026-03/tree/demo-start

The demo-start tag was the starting point of the [demo][demo] branch, on which I demonstrated debugging. Looking at that branch, you will notice that I make many small commits, including ones just to insert a breakpoint or to revert such a change again. Believe it or not, I always work this way while I'm debugging, because this makes it very easy to selectively undo and redo changes. I clean up the branch afterwards; more on this below. For the purpose of this demonstration, however, I have preserved the "dirty" branch.

[demo]: https://github.com/CentreForDigitalHumanities/programming-cafe-debugging-2026-03/compare/demo-start...demo?expand=1

The [live part of the demonstration][demolive] went until the demo-end tag. At that point, rendering of the mazes was working correctly but not the generation. I [continued debugging in the same way][demopost] after the demonstration. I solved a bug that caused the mazes to have cycles. In the end, I added a rule that mazes must have at least two rows and two columns, because the generation code crashes on a dead end in single-row and single-column grids. I could have addressed this by adding backtracking to the generation code instead, but decided to save myself that effort because single-row and single-column spanning trees are always a single straight path, which is not interesting, anyway.

[demolive]: https://github.com/CentreForDigitalHumanities/programming-cafe-debugging-2026-03/compare/demo-start...demo-end?expand=1
[demopost]: https://github.com/CentreForDigitalHumanities/programming-cafe-debugging-2026-03/compare/demo-end...demo?expand=1

When I reached a point where I was fairly confident that the code was working correctly, I considered the demo branch finished. I made a copy of the branch, demo-clean, which I [interactively rebased][rebase] in order to remove edits that I purely made in service of debugging and to merge commits that belong together. You can see the result [here][demo-clean]. While the history looks much simpler and tidier, its net code changes are identical to [those on the demo branch][demo]. Finally, I merged the demo-clean branch into the main branch and added this README.

[demo-clean]: https://github.com/CentreForDigitalHumanities/programming-cafe-debugging-2026-03/compare/demo-start...demo-clean?expand=1
[rebase]: https://git-scm.com/book/en/v2/Git-Tools-Rewriting-History

## Watching back the presentation

The presentation and demonstration were not recorded. However, by combining the materials in this repository, you can reconstruct for yourself what happened.

I started with a brief presentation about the tools that I use to debug. This was delivered with a clarification of a joke that I made in [the announcement][debug-session] about "reaching level 10". The [presentation slides](presentation.md) are formatted in plain text, which can be opened with most software out of the box. The triple dashes `---` separate slides.

> I used software that can actually present the sections between the dashes as separate slides. If you would like to repeat this experience, you can use the built-in [Slides plugin][slides] of [Obsidian][obsidian]. You can install this software for free. After opening Obsidian and either creating a new vault or opening an existing one, copy the [presentation.md](presentation.md) into your vault. Click on the file to view it, then click on the triple dots in the top right corner of the document view and click "start presentation".

[slides]: https://help.obsidian.md/plugins/slides
[obsidian]: https://obsidian.md/

After completing the slides, I switched to my code editor and terminal to demonstrate the debugging process that I described above. I went through a cycle roughly like below, which you can still see in the commits on the `demo` branch:

1. Run the tests and notice something that doesn't work.
2. Set a breakpoint.
3. Run the tests again, step through the code.
4. Find a mistake in the code.
5. Fix the mistake.
6. Run the tests again, pressing `c` for continue at the breakpoint to skip to the test results.
7. If the same test still fails, repeat from 3.
8. Remove the breakpoint.
9. Repeat from 1.

You can re-enact this process in the same order by cloning the repository locally. Make your own local copy of the `demo` branch:

``` shell
git branch demo origin/demo
```

then checkout one of the commits on the branch:

``` shell
git checkout demo~14
```

The number `14` indicates how many commits to go back from the tip of the branch. You can decrement this number one step at a time to go through all the demonstration commits. `demo~14` is the code as it was at the start of the presentation, i.e., the same commit as the `demo-start` tag. `demo~0` is the tip of the demo branch. `demo~8` is the last commit that was made during the live demonstration, i.e., the `demo-end` tag.

After checking out one of the commits, run the tests to see the errors that we were seeing at the Programming Café. If the tests stop at a breakpoint, you can choose between stepping through the code yourself (type `help` for available commands) or just typing `c` to skip to the end results of the tests. In commits `demo~7` and `demo~6`, type `q` instead, because you will keep hitting the breakpoint otherwise.

As a hint to what you should be noticing while stepping, you can peek at the commit message of the next commit. For example, if you are currently at `demo~13`, run this command:

``` shell
git log -1 demo~12
```

After advancing a commit, use this command to see the change that was made:

``` shell
git diff HEAD^!
```


## Contributing

The code in this repository was only written for demonstration purposes, so there is no need to further improve on it. However, the documentation still serves an educational purpose. If you see a way in which this README or any other part of the repositorycould be improved on, please feel welcome to submit an [issue ticket][newissue]. You may also directly submit a pull request if you have a very concrete suggestion. Thanks in advance!

[newissue]: https://github.com/CentreForDigitalHumanities/programming-cafe-debugging-2026-03/issues/new

## License

Licensed under the [EUPL][eupl].

[eupl]: https://joinup.ec.europa.eu/collection/eupl/eupl-text-eupl-12.
