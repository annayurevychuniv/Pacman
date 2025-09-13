import random
import pygame
from settings import (
    CELL, GRID_R, GRID_C, LEVEL_GOAL, FILL_ALL_PELLETS,
    FRAME_COLOR_OUTER, FRAME_COLOR_INNER, FRAME_WIDTH, FRAME_RADIUS, FRAME_GAP,
    WALL_COLOR_OUTER, WALL_COLOR_INNER, WALL_LINE_WIDTH, WALL_RADIUS, WALL_GAP
)
from entities import Pellet

class Labyrinth:
    def __init__(self, stage: int):
        self.pellets = []
        self.cells = [[0 for _ in range(GRID_C)] for _ in range(GRID_R)]
        self._build(stage)

    def _build(self, stage: int):
        for r in range(GRID_R):
            for c in range(GRID_C):
                if r in (0, GRID_R - 1) or c in (0, GRID_C - 1):
                    self.cells[r][c] = 1

        scatter = max(2, 20 - stage * 5)
        for r in range(2, GRID_R - 2, 2):
            for c in range(2, GRID_C - 2, 2):
                if random.randint(1, scatter) == 1:
                    self.cells[r][c] = 1
                    if random.randint(0, 1):
                        self.cells[r + random.choice([-1, 1])][c] = 1
                    else:
                        self.cells[r][c + random.choice([-1, 1])] = 1

        empties = [(r, c) for r in range(GRID_R) for c in range(GRID_C) if self.cells[r][c] == 0]
        if FILL_ALL_PELLETS:
            pick = empties
        else:
            random.shuffle(empties)
            pick = empties[:LEVEL_GOAL]

        self.pellets = [
            Pellet(c * CELL + CELL // 2, r * CELL + CELL // 2)
            for r, c in pick
        ]

    def _draw_double_rect(self, surf: pygame.Surface, rect: pygame.Rect,
                          color_outer, color_inner, width, radius, gap):
        try:
            pygame.draw.rect(surf, color_outer, rect, width, radius)
            inner = rect.inflate(-2 * gap, -2 * gap)
            if inner.w > 0 and inner.h > 0:
                pygame.draw.rect(surf, color_inner, inner, width, radius)
        except TypeError:
            pygame.draw.rect(surf, color_outer, rect, width)
            inner = rect.inflate(-2 * gap, -2 * gap)
            if inner.w > 0 and inner.h > 0:
                pygame.draw.rect(surf, color_inner, inner, width)

    def _draw_frame(self, surf: pygame.Surface):
        rect = pygame.Rect(0, 0, GRID_C * CELL, GRID_R * CELL)
        self._draw_double_rect(
            surf, rect,
            FRAME_COLOR_OUTER, FRAME_COLOR_INNER,
            FRAME_WIDTH, FRAME_RADIUS, FRAME_GAP
        )

    def draw(self, surf: pygame.Surface):
        self._draw_frame(surf)

        for r in range(GRID_R):
            for c in range(GRID_C):
                if self.cells[r][c] == 1 and not (r in (0, GRID_R - 1) or c in (0, GRID_C - 1)):
                    rect = pygame.Rect(c * CELL, r * CELL, CELL, CELL)
                    self._draw_double_rect(
                        surf, rect,
                        WALL_COLOR_OUTER, WALL_COLOR_INNER,
                        WALL_LINE_WIDTH, WALL_RADIUS, WALL_GAP
                    )

        for p in self.pellets:
            p.draw(surf)
