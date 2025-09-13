import pygame
from settings import CELL, CLR_BG, CLR_TXT, LEVEL_GOAL
from arena import Labyrinth
from entities import Muncher, Specter
from ui import show_level_clear, show_game_over

def _rules_for_level(stage: int):
    if stage <= 1:
        return dict(los_radius=4, ambush_steps=0, avoid_peers=False, scatter=False)
    if stage == 2:
        return dict(los_radius=6, ambush_steps=1, avoid_peers=True,  scatter=False)
    if stage == 3:
        return dict(los_radius=7, ambush_steps=2, avoid_peers=True,  scatter=True)
    return dict(los_radius=8, ambush_steps=3, avoid_peers=True, scatter=True)


def _make_level(stage: int):
    arena = Labyrinth(stage)
    hero = Muncher(CELL, CELL)
    rules = _rules_for_level(stage)

    mid_c = len(arena.cells[0]) // 2
    mid_r = len(arena.cells) // 2

    specters = [
        Specter(CELL * (mid_c - 1), CELL * (mid_r - 1), "pink",   "bfs",    pace_div=2, rules=rules.copy()),
        Specter(CELL * (mid_c),     CELL * (mid_r),     "red",    "greedy", pace_div=2, rules=rules.copy()),
        Specter(CELL * (mid_c + 1), CELL * (mid_r),     "purple", "random", pace_div=2, rules=rules.copy()),
    ]
    score = 0
    return arena, hero, specters, score


def run_game(window: pygame.Surface):
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 36)

    stage = 1
    arena, hero, specters, score = _make_level(stage)
    running = True

    while running:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    running = False
                elif ev.key == pygame.K_LEFT:
                    hero.move_dir = (-1, 0)
                elif ev.key == pygame.K_RIGHT:
                    hero.move_dir = (1, 0)
                elif ev.key == pygame.K_UP:
                    hero.move_dir = (0, -1)
                elif ev.key == pygame.K_DOWN:
                    hero.move_dir = (0, 1)

        window.fill(CLR_BG)

        hero.move(arena)

        for p in arena.pellets[:]:
            if hero.hitbox.colliderect(p.rect):
                arena.pellets.remove(p)
                score += 1

        if score >= LEVEL_GOAL:
            if show_level_clear(window):
                stage += 1
                arena, hero, specters, score = _make_level(stage)
            else:
                running = False
                break

        for sp in specters:
            sp.chase_or_flee(hero, arena, specters)

        lost = False
        for sp in specters:
            if hero.hitbox.colliderect(sp.rect):
                if show_game_over(window):
                    stage = 1
                    arena, hero, specters, score = _make_level(stage)
                else:
                    running = False
                lost = True
                break
        if lost:
            continue

        arena.draw(window)
        hero.draw(window)
        for sp in specters:
            sp.draw(window)

        window.blit(font.render(f"Score: {score}", True, CLR_TXT), (10, 10))
        window.blit(font.render(f"Goal: {LEVEL_GOAL}", True, CLR_TXT), (150, 10))
        window.blit(font.render(f"Level: {stage}", True, CLR_TXT), (300, 10))

        pygame.display.flip()
        clock.tick(10)
