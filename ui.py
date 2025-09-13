import pygame
from settings import WIDTH, HEIGHT, CLR_BG, CLR_TXT, UI_BTN_BG, UI_BTN_TXT, UI_BTN_HOV, UI_RADIUS

def _button(surf, center, text):
    btn_w, btn_h = 340, 88
    rect = pygame.Rect(0, 0, btn_w, btn_h); rect.center = center
    hover = rect.collidepoint(pygame.mouse.get_pos())
    fill = UI_BTN_HOV if hover else UI_BTN_BG
    shadow = rect.move(0, 8)
    pygame.draw.rect(surf, (0,0,0), shadow, border_radius=UI_RADIUS)
    pygame.draw.rect(surf, fill, rect, border_radius=UI_RADIUS)
    pygame.draw.rect(surf, (220,220,220), rect, width=2, border_radius=UI_RADIUS)
    label = pygame.font.Font(None, 56).render(text, True, UI_BTN_TXT)
    surf.blit(label, label.get_rect(center=rect.center))
    return rect

def _screen(title_text, button_text):
    surf = pygame.display.get_surface()
    title = pygame.font.Font(None, 104).render(title_text, True, CLR_TXT)
    title_rect = title.get_rect(midtop=(WIDTH//2, HEIGHT//2 - 160))
    clock = pygame.time.Clock()

    while True:
        clicked = False
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); return False
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE: pygame.quit(); return False
                if e.key in (pygame.K_RETURN, pygame.K_SPACE): clicked = True
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1: clicked = True

        surf.fill(CLR_BG)
        surf.blit(title, title_rect)
        btn = _button(surf, (WIDTH//2, HEIGHT//2 + 10), button_text)

        if clicked:
            if btn.collidepoint(pygame.mouse.get_pos()) or pygame.key.get_pressed()[pygame.K_RETURN] or pygame.key.get_pressed()[pygame.K_SPACE]:
                pygame.display.flip()
                return True

        pygame.display.flip()
        clock.tick(60)

def show_level_clear(window): return _screen("Level completed", "Continue")
def show_game_over(window):   return _screen("Game over", "Play again")
