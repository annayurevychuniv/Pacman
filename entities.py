import os
import pygame
import random
from settings import CELL, GRID_R, GRID_C
from algorithms import bfs, greedy

DIRS = [(-1,0),(1,0),(0,-1),(0,1)]

PACMAN_IMG = None
GHOST_IMG = {}

def load_sprites():
    global PACMAN_IMG, GHOST_IMG

    def _load_scaled(name):
        img = pygame.image.load(os.path.join("assets", name)).convert_alpha()
        return pygame.transform.smoothscale(img, (CELL, CELL))

    PACMAN_IMG = _load_scaled("pacman.png")
    GHOST_IMG = {
        "red":     _load_scaled("red_ghost.png"),
        "pink":    _load_scaled("pink_ghost.png"),
        "purple":  _load_scaled("purple_ghost.png"),
    }

def _has_los(arena, a, b):
    if a[0] == b[0]:
        r = a[0]
        c1, c2 = sorted([a[1], b[1]])
        for c in range(c1+1, c2):
            if arena.cells[r][c] == 1:
                return False
        return True
    if a[1] == b[1]:
        c = a[1]
        r1, r2 = sorted([a[0], b[0]])
        for r in range(r1+1, r2):
            if arena.cells[r][c] == 1:
                return False
        return True
    return False

class Muncher:
    def __init__(self, x, y):
        self.hitbox = pygame.Rect(x, y, CELL, CELL)
        self.step = CELL
        self.move_dir = (0, 0)
        self._angle = 0

    def move(self, arena):
        if   self.move_dir == (-1, 0): self._angle = 180
        elif self.move_dir == ( 1, 0): self._angle = 0
        elif self.move_dir == ( 0,-1): self._angle = 90
        elif self.move_dir == ( 0, 1): self._angle = 270

        nxt = self.hitbox.move(self.move_dir[0]*self.step, self.move_dir[1]*self.step)
        collides = any(
            nxt.colliderect(pygame.Rect(c*CELL, r*CELL, CELL, CELL))
            for r in range(GRID_R) for c in range(GRID_C) if arena.cells[r][c] == 1
        )
        if not collides:
            self.hitbox = nxt

    def draw(self, surf):
        surf.blit(pygame.transform.rotate(PACMAN_IMG, self._angle), self.hitbox.topleft)

class Specter:
    def __init__(self, x, y, color_name, strategy='bfs', rules=None):
        self.rect = pygame.Rect(x, y, CELL, CELL)
        self.color_name = color_name
        self.strategy = strategy
        self.move_period_ms = 120
        self.last_move_ms = 0
        self._cur_img = GHOST_IMG.get(self.color_name)
        self.rules = rules or {}
        self.prev_cell = None

    def _random_step(self, start, arena):
        dirs = [(-1,0),(1,0),(0,-1),(0,1)]
        random.shuffle(dirs)
        for d in dirs:
            u = (start[0]+d[0], start[1]+d[1])
            if 0 <= u[0] < GRID_R and 0 <= u[1] < GRID_C and arena.cells[u[0]][u[1]] == 0:
                return [start, u]
        return [start]

    def _pathfind(self, s, g, arena):
        if self.strategy == 'bfs':
            return bfs(s, g, arena.cells, GRID_R, GRID_C)
        if self.strategy == 'greedy':
            return greedy(s, g, arena.cells, GRID_R, GRID_C)
        if self.strategy == 'random':
            return self._random_step(s, arena)
        return self._random_step(s, arena)

    def _target_for_color(self, hero):
        pac = (hero.hitbox.y//CELL, hero.hitbox.x//CELL)
        dx, dy = hero.move_dir
        steps = int(self.rules.get("ambush_steps", 0))

        ahead = (max(0, min(GRID_R-1, pac[0] + dy*steps)),
                 max(0, min(GRID_C-1, pac[1] + dx*steps)))

        if self.color_name == "red":
            return ahead if steps > 0 else pac
        elif self.color_name == "pink":
            extra = 2
            return (max(0, min(GRID_R-1, ahead[0] + dy*extra)),
                    max(0, min(GRID_C-1, ahead[1] + dx*extra)))
        elif self.color_name == "purple":
            return (max(0, min(GRID_R-1, ahead[0] + dx*2)),
                    max(0, min(GRID_C-1, ahead[1] - dy*2)))
        return pac

    def chase_or_flee(self, hero, arena, peers=None):
        now = pygame.time.get_ticks()
        if now - self.last_move_ms < self.move_period_ms:
            return

        peers = peers or []
        s = (self.rect.y//CELL, self.rect.x//CELL)

        scatter = bool(self.rules.get("scatter", False))
        if scatter:
            period = 7000   # мс
            on_ms  = 4000
            phase = now % period
            if phase < on_ms:
                corners = [(1,1), (1, GRID_C-2), (GRID_R-2, 1), (GRID_R-2, GRID_C-2)]
                tgt = random.choice(corners)
            else:
                tgt = self._target_for_color(hero)
        else:
            tgt = self._target_for_color(hero)

        if arena.cells[tgt[0]][tgt[1]] == 1:
            tgt = (hero.hitbox.y//CELL, hero.hitbox.x//CELL)

        los_r = int(self.rules.get("los_radius", 9999))
        pac = (hero.hitbox.y//CELL, hero.hitbox.x//CELL)
        dist = abs(pac[0]-s[0]) + abs(pac[1]-s[1])
        sees_pac = (dist <= los_r) and _has_los(arena, s, pac)

        if not sees_pac:
            path = self._random_step(s, arena)
        else:
            path = self._pathfind(s, tgt, arena)

        if len(path) <= 1:
            path = self._random_step(s, arena)

        if len(path) > 1:
            nxt = path[1]

            if abs(nxt[0]-s[0]) + abs(nxt[1]-s[1]) != 1:
                best = s; bestd = 10**9
                for d in [(-1,0),(1,0),(0,-1),(0,1)]:
                    u = (s[0]+d[0], s[1]+d[1])
                    if 0 <= u[0] < GRID_R and 0 <= u[1] < GRID_C and arena.cells[u[0]][u[1]] == 0:
                        dscore = abs(u[0]-tgt[0]) + abs(u[1]-tgt[1])
                        if dscore < bestd:
                            bestd, best = dscore, u
                nxt = best

            if self.prev_cell and nxt == self.prev_cell:
                candidates = []
                for d in [(-1,0),(1,0),(0,-1),(0,1)]:
                    u = (s[0]+d[0], s[1]+d[1])
                    if 0 <= u[0] < GRID_R and 0 <= u[1] < GRID_C and arena.cells[u[0]][u[1]] == 0 and u != self.prev_cell:
                        candidates.append((abs(u[0]-tgt[0]) + abs(u[1]-tgt[1]), u))
                if candidates:
                    random.shuffle(candidates)
                    candidates.sort()
                    nxt = candidates[0][1]

            if self.rules.get("avoid_peers", False):
                occupied = {(g.rect.y//CELL, g.rect.x//CELL) for g in peers if g is not self}
                if nxt in occupied:
                    for d in [(-1,0),(1,0),(0,-1),(0,1)]:
                        u = (s[0]+d[0], s[1]+d[1])
                        if 0 <= u[0] < GRID_R and 0 <= u[1] < GRID_C and arena.cells[u[0]][u[1]] == 0 and u not in occupied:
                            nxt = u; break

            self.prev_cell = s
            self.rect.topleft = (nxt[1]*CELL, nxt[0]*CELL)
            self.last_move_ms = now

    def draw(self, surf):
        surf.blit(self._cur_img, self.rect.topleft)


class Pellet:
    _img = None

    def __init__(self, cx, cy):
        if Pellet._img is None:
            path = os.path.join("assets", "coin.png")
            img = pygame.image.load(path).convert_alpha()
            Pellet._img = pygame.transform.smoothscale(img, (CELL // 2, CELL // 2))
        self.rect = Pellet._img.get_rect(center=(cx, cy))

    def draw(self, surf):
        surf.blit(Pellet._img, self.rect.topleft)
