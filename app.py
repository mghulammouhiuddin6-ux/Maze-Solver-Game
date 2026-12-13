import time

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from search import ALGORITHMS, generate, measure

st.set_page_config(page_title="AI Maze Solver", layout="wide")
s = st.session_state

COLORS = {"open": (245, 247, 250), "wall": (31, 58, 77), "explored": (143, 211, 232),
          "path": (34, 177, 76), "start": (30, 111, 255), "goal": (229, 57, 53)}


def reset_run():
    s.result, s.step, s.playing = None, 0, False


def new_maze(empty=False):
    n = s.size
    s.n = n
    s.walls = set() if empty else generate(n)
    s.start, s.goal = (0, 0), ((n - 1) // 2 * 2, (n - 1) // 2 * 2)
    s.clicks = s.get("clicks", 0)
    reset_run()


def cell_kind(cell, explored, path):
    if cell == s.start:
        return "start"
    if cell == s.goal:
        return "goal"
    if cell in s.walls:
        return "wall"
    if cell in path:
        return "path"
    return "explored" if cell in explored else "open"


st.sidebar.header("Controls")
st.sidebar.slider("Maze size", 10, 30, 21, key="size", on_change=new_maze)
if "walls" not in s:
    new_maze()
st.sidebar.button("Generate random maze", on_click=new_maze)
st.sidebar.button("Clear grid", on_click=new_maze, args=(True,))
tool = st.sidebar.radio("Click on the grid to", ["Toggle wall", "Set start", "Set goal"])
algo = st.sidebar.selectbox("Algorithm", ALGORITHMS, on_change=reset_run)
speed = st.sidebar.slider("Speed (cells per frame)", 1, 20, 4)

st.title("AI-Based Maze Solver and Pathfinding Visualizer")
run, pause, reset = st.columns(3)
if run.button("Run / Resume", width="stretch"):
    if s.result is None or s.step >= len(s.result[0]) + len(s.result[1]):
        s.result, s.step = measure(algo, s.n, s.walls, s.start, s.goal), 0
    s.playing = True
if pause.button("Pause", width="stretch"):
    s.playing = False
reset.button("Reset", on_click=reset_run, width="stretch")

n = s.n
explored, path, ms = s.result or ([], [], 0)
total = len(explored) + len(path)
shown_explored = set(explored[:s.step])
shown_path = set(path[:max(0, s.step - len(explored))])
cells = [(r, c) for r in range(n) for c in range(n)]
kinds = [cell_kind(cell, shown_explored, shown_path) for cell in cells]

if s.playing:
    image = np.array([COLORS[k] for k in kinds], dtype=np.uint8).reshape(n, n, 3)
    size = 600 // n
    image = np.kron(image, np.ones((size, size, 1), dtype=np.uint8))
    st.image(image)
else:
    fig = go.Figure(go.Scatter(
        x=[c for _, c in cells], y=[r for r, _ in cells], mode="markers",
        marker=dict(symbol="square", size=520 / n,
                    color=["rgb%s" % (COLORS[k],) for k in kinds]),
        hoverinfo="none"))
    fig.update_layout(width=600, height=600, margin=dict(l=0, r=0, t=0, b=0),
                      xaxis=dict(visible=False, range=[-0.5, n - 0.5], fixedrange=True),
                      yaxis=dict(visible=False, range=[n - 0.5, -0.5], fixedrange=True))
    # A new key after each click lets the same cell be clicked again
    event = st.plotly_chart(fig, key=f"grid{s.clicks}", on_select="rerun",
                            selection_mode="points", width="content",
                            config={"displayModeBar": False})
    points = event.selection.points
    if points:
        cell = (int(points[0]["y"]), int(points[0]["x"]))
        if tool == "Toggle wall" and cell not in (s.start, s.goal):
            s.walls ^= {cell}
        elif tool == "Set start" and cell != s.goal:
            s.walls.discard(cell)
            s.start = cell
        elif tool == "Set goal" and cell != s.start:
            s.walls.discard(cell)
            s.goal = cell
        s.clicks += 1
        reset_run()
        st.rerun()

if s.result and s.step >= total:
    if path:
        st.success(f"{algo}: route found. Path length {len(path) - 1}, "
                   f"explored {len(explored)} cells, {ms:.3f} ms.")
    else:
        st.error(f"{algo}: no route exists. Explored {len(explored)} cells.")

st.subheader("Comparison on this maze")
if st.checkbox("Compare all algorithms"):
    rows = []
    for name in ALGORITHMS:
        e, p, t = measure(name, s.n, s.walls, s.start, s.goal)
        rows.append({"Algorithm": name, "Path length": len(p) - 1 if p else "No route",
                     "Explored cells": len(e), "Time (ms)": round(t, 3)})
    st.table(rows)

if s.playing:
    if s.step < total:
        s.step = min(total, s.step + speed)
        time.sleep(0.08)
    else:
        s.playing = False
    st.rerun()
