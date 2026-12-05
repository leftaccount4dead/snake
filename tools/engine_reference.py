#!/usr/bin/env python3
"""Line-by-line port of SnakeEngine.swift, used to sanity-check the game rules
on a machine without a Swift toolchain. Keep in sync with the Swift version."""

import random

UP, DOWN, LEFT, RIGHT = "up", "down", "left", "right"
OFFSET = {UP: (0, -1), DOWN: (0, 1), LEFT: (-1, 0), RIGHT: (1, 0)}
OPPOSITE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}


class Engine:
    def __init__(self, columns=20, rows=20, speed=1.0, starting_food=None):
        self.columns = max(columns, 8)
        self.rows = max(rows, 8)
        self.speed = max(speed, 0.4)
        mx, my = self.columns // 2, self.rows // 2
        self.snake = [(mx, my), (mx - 1, my), (mx - 2, my)]
        self.direction = RIGHT
        self.score = 0
        self.state = "ready"
        self.queue = []
        self.food = starting_food if starting_food is not None else self._free_cell()

    # --- derived ---
    @property
    def head(self):
        return self.snake[0]

    @property
    def tick_interval(self):
        return max(0.065, (0.17 - self.score * 0.0045) * self.speed)

    @property
    def is_playing(self):
        return self.state == "playing"

    # --- controls ---
    def start(self):
        if self.state in ("ready", "gameOver"):
            self.state = "playing"

    def toggle_pause(self):
        if self.state == "playing":
            self.state = "paused"
        elif self.state == "paused":
            self.state = "playing"

    def turn(self, new_direction):
        if self.state not in ("playing", "ready"):
            return
        reference = self.queue[-1] if self.queue else self.direction
        if new_direction == OPPOSITE.get(reference) or new_direction == reference:
            return
        if len(self.queue) < 2:
            self.queue.append(new_direction)
            if self.state == "ready":
                self.state = "playing"

    # --- tick ---
    def step(self):
        if self.state != "playing":
            return
        if self.queue:
            nxt = self.queue.pop(0)
            if nxt != OPPOSITE.get(self.direction):
                self.direction = nxt

        dx, dy = OFFSET[self.direction]
        new_head = (self.head[0] + dx, self.head[1] + dy)

        if not (0 <= new_head[0] < self.columns and 0 <= new_head[1] < self.rows):
            self.state = "gameOver"
            return

        eats = new_head == self.food
        body = list(self.snake)
        if not eats and body:
            body.pop()
        if new_head in body:
            self.state = "gameOver"
            return

        self.snake.insert(0, new_head)
        if eats:
            self.score += 1
            self.food = self._free_cell()
        else:
            self.snake.pop()

    def _free_cell(self):
        taken = set(self.snake)
        free = [(x, y) for y in range(self.rows) for x in range(self.columns)
                if (x, y) not in taken]
        return random.choice(free) if free else (0, 0)


# ------------------------------------------------------------------ checks
failures = []


def check(name, condition, detail=""):
    if condition:
        print(f"  ok   {name}")
    else:
        print(f"  FAIL {name} {detail}")
        failures.append(name)


def walk_into_food(engine, limit=200):
    """Greedy pathing so we can grow the snake reliably."""
    for _ in range(limit):
        if engine.state != "playing":
            return
        hx, hy = engine.head
        fx, fy = engine.food
        if engine.score >= 3:
            return
        options = []
        if fx != hx:
            options.append(RIGHT if fx > hx else LEFT)
        if fy != hy:
            options.append(DOWN if fy > hy else UP)
        for option in options:
            before = engine.head
            engine.turn(option)
            engine.step()
            if engine.state == "gameOver":
                return
            if engine.head != before:
                break
        else:
            engine.step()


print("initial state")
e = Engine()
check("state is ready", e.state == "ready")
check("three segments", len(e.snake) == 3)
check("food outside snake", e.food not in e.snake)
check("food inside board",
      0 <= e.food[0] < e.columns and 0 <= e.food[1] < e.rows)

print("no movement before start")
e = Engine()
e.step()
check("snake unchanged", len(e.snake) == 3)

print("reverse turn rejected")
e = Engine()
e.start()
e.turn(LEFT)
e.step()
check("still moving right", e.direction == RIGHT)

print("queued turns both apply")
e = Engine()
e.start()
e.turn(UP)
e.turn(LEFT)
head = e.head
e.step()
check("first turn applied", e.direction == UP)
check("head moved up", e.head == (head[0], head[1] - 1))
e.step()
check("second turn applied", e.direction == LEFT)

print("wall ends the game")
e = Engine(columns=10, rows=10)
e.start()
for _ in range(10):
    e.step()
check("game over at wall", e.state == "gameOver")

print("eating grows and scores")
e = Engine(starting_food=(11, 10))  # head starts at (10, 10) moving right
e.start()
start_len, start_score = len(e.snake), e.score
e.step()
check("score went up", e.score == start_score + 1, f"score={e.score}")
check("snake grew", len(e.snake) == start_len + 1)
check("new food placed", e.food != (11, 10) and e.food not in e.snake)
check("no overlap", len(set(e.snake)) == len(e.snake))

print("food directly above is eaten after a turn")
e = Engine(starting_food=(10, 9))
e.start()
e.turn(UP)
e.step()
check("ate upward", e.score == 1, f"score={e.score}")

print("no overlapping segments across long random play")
random.seed(7)
for game in range(40):
    e = Engine()
    e.start()
    for _ in range(300):
        if e.state != "playing":
            break
        e.turn(random.choice([UP, DOWN, LEFT, RIGHT]))
        e.step()
        if len(set(e.snake)) != len(e.snake):
            check(f"self overlap game {game}", False)
            break
        if any(not (0 <= x < e.columns and 0 <= y < e.rows) for x, y in e.snake):
            check(f"out of bounds game {game}", False)
            break
else:
    check("no overlaps in 40 random games", True)

print("speed increases with score")
e = Engine(starting_food=(11, 10))
base = e.tick_interval
e.start()
e.step()
check("faster after eating", e.tick_interval < base,
      f"{base:.4f} -> {e.tick_interval:.4f}")

print("difficulty changes pace")
check("easy slower than expert",
      Engine(14, 14, 1.35).tick_interval > Engine(24, 24, 0.78).tick_interval)

print("pausing stops movement")
e = Engine()
e.start()
e.toggle_pause()
head = e.head
e.step()
check("no move while paused", e.head == head and e.state == "paused")

print()
if failures:
    print(f"{len(failures)} FAILED: {failures}")
    raise SystemExit(1)
print("all checks passed")
