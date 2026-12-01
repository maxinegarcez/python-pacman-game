# -*- coding: utf-8 -*-
"""
Created on Tue Dec  1 13:52:25 2026

@author: maxin
"""

# -*- coding: utf-8 -*-

# ==================================================
# 05 - PAC-MAN GAME
# Python Arcade | Interactive Graphics
# Spyder IDE | Inline + Qt
# ==================================================

import numpy as np
import matplotlib

from IPython import get_ipython

ipython = get_ipython()

if ipython is not None:
    ipython.run_line_magic("matplotlib", "inline")

import matplotlib.pyplot as plt

from matplotlib.animation import FuncAnimation
from matplotlib.patches import Rectangle, Circle, Wedge
from matplotlib.widgets import Button

# ==================================================
# 00 - ENVIRONMENT DIAGNOSTICS
# ==================================================

print("=" * 55)
print("PAC-MAN GAME")
print("NumPy:", np.__version__)
print("Matplotlib:", matplotlib.__version__)
print("Backend:", matplotlib.get_backend())
print("=" * 55)

# ==================================================
# 01 - GAME CONFIGURATION
# ==================================================

BACKGROUND = "#000008"
WALL_COLOR = "#1738D0"
WALL_BORDER = "#426CFF"
PACMAN_COLOR = "#FFDF00"

rng = np.random.default_rng()

# ==================================================
# 02 - MAZE DESIGN
# ==================================================

MAZE = [
    "#####################",
    "#o........#........o#",
    "#.###.###.#.###.###.#",
    "#...................#",
    "#.###.#.#####.#.###.#",
    "#.....#...#...#.....#",
    "#####.###.#.###.#####",
    "#......... .........#",
    "#.###.#.#####.#.###.#",
    "#.....#.......#.....#",
    "#####.#.## ##.#.#####",
    "#.......#   #.......#",
    "#.###.#.#####.#.###.#",
    "#.....#.......#.....#",
    "#####.#.#####.#.#####",
    "#.........#.........#",
    "#.###.###.#.###.###.#",
    "#o..#..... .....#..o#",
    "###.#.#.#####.#.#.###",
    "#...................#",
    "#####################"
]

ROWS = len(MAZE)
COLS = len(MAZE[0])

assert all(len(row) == COLS for row in MAZE)

grid = np.array([list(row) for row in MAZE])

START = (17, 10)

GHOST_STARTS = [
    (7, 10),
    (9, 10),
    (13, 10),
    (3, 10)
]

GHOST_COLORS = [
    "#FF304F",
    "#FF80C0",
    "#00E5FF",
    "#FF9B30"
]

DIRECTIONS = {
    "left": (0, -1),
    "right": (0, 1),
    "up": (-1, 0),
    "down": (1, 0)
}

ANGLES = {
    (0, 1): 0,
    (-1, 0): 90,
    (0, -1): 180,
    (1, 0): 270
}

# ==================================================
# 03 - GAME STATE
# ==================================================

state = {
    "running": False,
    "game_over": False,
    "victory": False,
    "score": 0,
    "high_score": 0,
    "lives": 3,
    "frame": 0,
    "power": 0,
    "invincible": 0,
    "player": START,
    "direction": (0, 0),
    "requested_direction": (0, 0)
}

ghosts = []

pellets = set()
power_pellets = set()

# ==================================================
# 04 - COORDINATE CONVERSION
# ==================================================

def coordinates(position):

    row, col = position

    return (
        col + 0.5,
        ROWS - row - 0.5
    )


def valid_position(position):

    row, col = position

    if not (0 <= row < ROWS):
        return False

    if not (0 <= col < COLS):
        return False

    return grid[row, col] != "#"


def move(position, direction):

    return (
        position[0] + direction[0],
        position[1] + direction[1]
    )

# ==================================================
# 05 - INITIALIZE PELLETS
# ==================================================

def initialize_pellets():

    pellets.clear()
    power_pellets.clear()

    for row in range(ROWS):

        for col in range(COLS):

            if grid[row, col] == ".":

                pellets.add((row, col))

            elif grid[row, col] == "o":

                power_pellets.add((row, col))


initialize_pellets()

# ==================================================
# 06 - DRAW MAZE
# ==================================================

def draw_maze(fig, ax):

    fig.patch.set_facecolor(BACKGROUND)

    ax.set_facecolor(BACKGROUND)

    ax.set_xlim(0, COLS)
    ax.set_ylim(0, ROWS)

    ax.set_aspect("equal")
    ax.axis("off")

    for row in range(ROWS):

        for col in range(COLS):

            if grid[row, col] == "#":

                ax.add_patch(
                    Rectangle(
                        (col + 0.04,
                         ROWS - row - 0.96),
                        0.92,
                        0.92,
                        facecolor=WALL_COLOR,
                        edgecolor=WALL_BORDER,
                        linewidth=0.7
                    )
                )

    ax.set_title(
        "PAC-MAN",
        color=PACMAN_COLOR,
        fontsize=25,
        fontweight="bold",
        pad=18
    )

# ==================================================
# 07 - PELLET GRAPHICS
# ==================================================

def create_pellet_artists(ax):

    normal_artists = {}
    power_artists = {}

    for position in pellets:

        patch = Circle(
            coordinates(position),
            0.075,
            facecolor="#FFE6BB",
            edgecolor="none",
            zorder=3
        )

        ax.add_patch(patch)

        normal_artists[position] = patch

    for position in power_pellets:

        patch = Circle(
            coordinates(position),
            0.19,
            facecolor="#FFFFFF",
            edgecolor="none",
            zorder=3
        )

        ax.add_patch(patch)

        power_artists[position] = patch

    return normal_artists, power_artists

# ==================================================
# 08 - PAC-MAN GRAPHICS
# ==================================================

def create_pacman(ax):

    patch = Wedge(
        coordinates(START),
        0.43,
        35,
        325,
        facecolor=PACMAN_COLOR,
        edgecolor="none",
        zorder=10
    )

    ax.add_patch(patch)

    return patch

# ==================================================
# 09 - GHOST GRAPHICS
# ==================================================

def create_ghost(ax, position, color):

    x, y = coordinates(position)

    head = Circle(
        (x, y + 0.08),
        0.39,
        facecolor=color,
        edgecolor="none",
        zorder=8
    )

    body = Rectangle(
        (x - 0.39, y - 0.35),
        0.78,
        0.45,
        facecolor=color,
        edgecolor="none",
        zorder=8
    )

    ax.add_patch(head)
    ax.add_patch(body)

    eyes = []
    pupils = []

    for side in [-1, 1]:

        eye = Circle(
            (x + side * 0.15, y + 0.12),
            0.12,
            facecolor="white",
            edgecolor="none",
            zorder=9
        )

        pupil = Circle(
            (x + side * 0.15 + 0.03,
             y + 0.12),
            0.055,
            facecolor="#1738D0",
            edgecolor="none",
            zorder=10
        )

        ax.add_patch(eye)
        ax.add_patch(pupil)

        eyes.append(eye)
        pupils.append(pupil)

    return {
        "position": position,
        "start": position,
        "color": color,
        "direction": (0, 1),
        "head": head,
        "body": body,
        "eyes": eyes,
        "pupils": pupils
    }

# ==================================================
# 10 - UPDATE GHOST GRAPHICS
# ==================================================

def update_ghost_graphics(ghost):

    x, y = coordinates(
        ghost["position"]
    )

    color = ghost["color"]

    if state["power"] > 0:

        color = "#253CFF"

        if state["power"] < 20:

            if state["frame"] % 6 < 3:

                color = "#EEEEEE"

    ghost["head"].center = (
        x, y + 0.08
    )

    ghost["head"].set_facecolor(color)

    ghost["body"].set_xy(
        (x - 0.39, y - 0.35)
    )

    ghost["body"].set_facecolor(color)

    dr, dc = ghost["direction"]

    for index, side in enumerate([-1, 1]):

        ghost["eyes"][index].center = (
            x + side * 0.15,
            y + 0.12
        )

        ghost["pupils"][index].center = (
            x + side * 0.15 + dc * 0.04,
            y + 0.12 - dr * 0.04
        )

# ==================================================
# 11 - STATIC PLOT | SPYDER IDE
# ==================================================

fig_static, ax_static = plt.subplots(
    figsize=(9, 9)
)

draw_maze(fig_static, ax_static)

create_pellet_artists(ax_static)

create_pacman(ax_static)

for position, color in zip(
    GHOST_STARTS,
    GHOST_COLORS
):

    create_ghost(
        ax_static,
        position,
        color
    )

fig_static.text(
    0.5,
    0.04,
    "PYTHON ARCADE | PAC-MAN",
    color="#FFDF00",
    fontsize=12,
    ha="center"
)

plt.show()

plt.close(fig_static)

print("Static plot generated successfully")

# ==================================================
# 12 - INTERACTIVE BACKEND
# ==================================================

if ipython is not None:

    ipython.run_line_magic(
        "matplotlib",
        "qt"
    )

print(
    "Interactive backend:",
    matplotlib.get_backend()
)

# ==================================================
# 13 - INTERACTIVE WINDOW
# ==================================================

fig, ax = plt.subplots(
    figsize=(9, 10)
)

fig.canvas.manager.set_window_title(
    "Pac-Man | Python Arcade"
)

fig.subplots_adjust(
    left=0.05,
    right=0.95,
    top=0.86,
    bottom=0.15
)

draw_maze(fig, ax)

pellet_artists, power_artists = (
    create_pellet_artists(ax)
)

pacman = create_pacman(ax)

for position, color in zip(
    GHOST_STARTS,
    GHOST_COLORS
):

    ghosts.append(
        create_ghost(
            ax,
            position,
            color
        )
    )

# ==================================================
# 14 - SCOREBOARD
# ==================================================

score_text = fig.text(
    0.08,
    0.95,
    "SCORE: 00000",
    color="white",
    fontsize=12,
    fontweight="bold"
)

high_text = fig.text(
    0.92,
    0.95,
    "HIGH SCORE: 00000",
    color=PACMAN_COLOR,
    fontsize=12,
    fontweight="bold",
    ha="right"
)

lives_text = fig.text(
    0.08,
    0.91,
    "LIVES: 3",
    color=PACMAN_COLOR,
    fontsize=12
)

power_text = fig.text(
    0.92,
    0.91,
    "",
    color="#00E5FF",
    fontsize=11,
    ha="right"
)

message = ax.text(
    COLS / 2,
    ROWS / 2,
    "PAC-MAN\n\nPRESS ENTER TO START",
    color=PACMAN_COLOR,
    fontsize=16,
    fontweight="bold",
    ha="center",
    va="center",
    bbox={
        "facecolor": "#000008",
        "edgecolor": "#FFDF00",
        "alpha": 0.95,
        "boxstyle": "round,pad=1"
    },
    zorder=30
)

# ==================================================
# 15 - RESET POSITIONS
# ==================================================

def reset_positions():

    state["player"] = START

    state["direction"] = (0, 0)

    state["requested_direction"] = (0, 0)

    state["invincible"] = 25

    for ghost in ghosts:

        ghost["position"] = ghost["start"]

        ghost["direction"] = (0, 1)

# ==================================================
# 16 - RESTART GAME
# ==================================================

def reset_game(event=None):

    state["running"] = True
    state["game_over"] = False
    state["victory"] = False
    state["score"] = 0
    state["lives"] = 3
    state["frame"] = 0
    state["power"] = 0

    initialize_pellets()

    reset_positions()

    for patch in pellet_artists.values():

        patch.set_visible(True)

    for patch in power_artists.values():

        patch.set_visible(True)

    message.set_visible(False)

    btn_pause.label.set_text("Pause")

    fig.canvas.draw_idle()

# ==================================================
# 17 - PAC-MAN MOVEMENT
# ==================================================

def update_player():

    requested = move(
        state["player"],
        state["requested_direction"]
    )

    if valid_position(requested):

        state["direction"] = (
            state["requested_direction"]
        )

    next_position = move(
        state["player"],
        state["direction"]
    )

    if valid_position(next_position):

        state["player"] = next_position

# ==================================================
# 18 - COLLECT PELLETS
# ==================================================

def collect_pellets():

    position = state["player"]

    if position in pellets:

        pellets.remove(position)

        pellet_artists[position].set_visible(
            False
        )

        state["score"] += 10

    if position in power_pellets:

        power_pellets.remove(position)

        power_artists[position].set_visible(
            False
        )

        state["score"] += 50

        state["power"] = 80

# ==================================================
# 19 - GHOST ARTIFICIAL INTELLIGENCE
# ==================================================

def update_ghost(ghost, index):

    options = []

    for direction in DIRECTIONS.values():

        position = move(
            ghost["position"],
            direction
        )

        if valid_position(position):

            options.append(
                (direction, position)
            )

    if not options:

        return

    reverse = (
        -ghost["direction"][0],
        -ghost["direction"][1]
    )

    filtered = [
        option
        for option in options
        if option[0] != reverse
    ]

    if filtered:

        options = filtered

    player = np.array(
        state["player"]
    )

    distances = [
        np.linalg.norm(
            np.array(position) - player
        )
        for direction, position in options
    ]

    # Frightened mode: escape Pac-Man

    if state["power"] > 0:

        selected = int(
            np.argmax(distances)
        )

    # Chase mode

    elif rng.random() < 0.70 + index * 0.05:

        selected = int(
            np.argmin(distances)
        )

    # Random exploration

    else:

        selected = int(
            rng.integers(len(options))
        )

    direction, position = options[selected]

    ghost["direction"] = direction

    ghost["position"] = position

# ==================================================
# 20 - COLLISION DETECTION
# ==================================================

def check_collisions(
    old_player,
    old_ghost_positions
):

    if state["invincible"] > 0:

        return

    for index, ghost in enumerate(ghosts):

        same_position = (
            ghost["position"] == state["player"]
        )

        crossed_positions = (
            old_player == ghost["position"]
            and old_ghost_positions[index]
            == state["player"]
        )

        if same_position or crossed_positions:

            if state["power"] > 0:

                state["score"] += 200

                ghost["position"] = ghost["start"]

            else:

                state["lives"] -= 1

                if state["lives"] <= 0:

                    finish_game(False)

                else:

                    reset_positions()

                break

# ==================================================
# 21 - GAME OVER / VICTORY
# ==================================================

def finish_game(victory):

    state["running"] = False

    state["game_over"] = True

    state["victory"] = victory

    title = (
        "YOU WIN!"
        if victory
        else "GAME OVER"
    )

    message.set_text(
        f"{title}\n\n"
        f"SCORE: {state['score']}\n\n"
        f"PRESS R TO RESTART"
    )

    message.set_visible(True)

# ==================================================
# 22 - PAUSE / PLAY
# ==================================================

def toggle_pause(event=None):

    if state["game_over"]:

        return

    state["running"] = not state["running"]

    if state["running"]:

        message.set_visible(False)

        btn_pause.label.set_text("Pause")

    else:

        message.set_text("PAUSED")

        message.set_visible(True)

        btn_pause.label.set_text("Resume")

    fig.canvas.draw_idle()

# ==================================================
# 23 - KEYBOARD CONTROLS
# ==================================================

def keyboard(event):

    aliases = {
        "w": "up",
        "a": "left",
        "s": "down",
        "d": "right"
    }

    key = aliases.get(
        event.key,
        event.key
    )

    if key in DIRECTIONS:

        state["requested_direction"] = (
            DIRECTIONS[key]
        )

    elif key in ["enter", "r"]:

        reset_game()

    elif key == " ":

        toggle_pause()

    elif key == "escape":

        plt.close(fig)


fig.canvas.mpl_connect(
    "key_press_event",
    keyboard
)

# ==================================================
# 24 - ANIMATION ENGINE
# ==================================================

def animate(frame):

    if state["running"]:

        state["frame"] += 1

        old_player = state["player"]

        old_ghost_positions = [
            ghost["position"]
            for ghost in ghosts
        ]

        # Pac-Man movement

        if state["frame"] % 3 == 0:

            update_player()

            collect_pellets()

        # Ghost movement

        ghost_interval = (
            6 if state["power"] > 0 else 4
        )

        if state["frame"] % ghost_interval == 0:

            for index, ghost in enumerate(ghosts):

                update_ghost(
                    ghost,
                    index
                )

        check_collisions(
            old_player,
            old_ghost_positions
        )

        if state["power"] > 0:

            state["power"] -= 1

        if state["invincible"] > 0:

            state["invincible"] -= 1

        if not pellets and not power_pellets:

            finish_game(True)

    # Pac-Man mouth animation

    mouth = (
        8 + 32 * abs(
            np.sin(state["frame"] * 0.4)
        )
    )

    angle = ANGLES.get(
        state["direction"],
        0
    )

    pacman.set_center(
        coordinates(state["player"])
    )

    pacman.set_theta1(
        angle + mouth
    )

    pacman.set_theta2(
        angle + 360 - mouth
    )

    # Flash after losing a life

    pacman.set_alpha(
        0.35
        if state["invincible"] > 0
        and state["frame"] % 4 < 2
        else 1.0
    )

    # Ghost rendering

    for ghost in ghosts:

        update_ghost_graphics(ghost)

    # Power pellet pulse

    for position in power_pellets:

        power_artists[position].set_radius(
            0.16 + 0.05 * abs(
                np.sin(state["frame"] * 0.2)
            )
        )

    # Scoreboard

    state["high_score"] = max(
        state["high_score"],
        state["score"]
    )

    score_text.set_text(
        f"SCORE: {state['score']:05d}"
    )

    high_text.set_text(
        f"HIGH SCORE: {state['high_score']:05d}"
    )

    lives_text.set_text(
        f"LIVES: {state['lives']}"
    )

    power_text.set_text(
        "POWER MODE!"
        if state["power"] > 0
        else ""
    )

# ==================================================
# 25 - INTERACTIVE BUTTONS
# ==================================================

def create_button(position, label):

    button_ax = fig.add_axes(position)

    button = Button(
        button_ax,
        label,
        color="#1738D0",
        hovercolor="#426CFF"
    )

    button.label.set_color("white")

    return button


btn_start = create_button(
    [0.08, 0.065, 0.25, 0.045],
    "Start / Restart"
)

btn_start.on_clicked(reset_game)


btn_pause = create_button(
    [0.375, 0.065, 0.25, 0.045],
    "Pause"
)

btn_pause.on_clicked(toggle_pause)


btn_exit = create_button(
    [0.67, 0.065, 0.25, 0.045],
    "Exit"
)

btn_exit.on_clicked(
    lambda event: plt.close(fig)
)

fig.text(
    0.5,
    0.025,
    "ARROWS / WASD | SPACE: PAUSE | R: RESTART",
    color="#AAAAAA",
    fontsize=9,
    ha="center"
)

# ==================================================
# 26 - RUN GAME
# ==================================================

animation = FuncAnimation(
    fig,
    animate,
    interval=80,
    blit=False,
    cache_frame_data=False
)

fig._animation = animation

fig._controls = [
    btn_start,
    btn_pause,
    btn_exit
]

# ==================================================
# 27 - EXECUTION SUMMARY
# ==================================================

print("=" * 55)
print("PAC-MAN GAME")
print("Maze:", ROWS, "x", COLS)
print("Ghosts:", len(ghosts))
print("Pellets:", len(pellets))
print("Power pellets:", len(power_pellets))
print("Static plot: GENERATED")
print("Interactive game: READY")
print("Collision detection: ENABLED")
print("Ghost AI: ENABLED")
print("Backend:", matplotlib.get_backend())
print("=" * 55)

plt.show(block=False)