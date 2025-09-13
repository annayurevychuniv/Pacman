import os, pygame
from settings import WIDTH, HEIGHT, TITLE, NOFRAME, WHITE_ICON_IN_FRAMED
from game import run_game
from entities import load_sprites

def main():
    os.environ['SDL_VIDEO_CENTERED'] = '1'
    pygame.init()
    flags = pygame.NOFRAME if NOFRAME else 0
    window = pygame.display.set_mode((WIDTH, HEIGHT), flags)
    pygame.display.set_caption(TITLE)
    if not NOFRAME and WHITE_ICON_IN_FRAMED:
        white_icon = pygame.Surface((32, 32), pygame.SRCALPHA); white_icon.fill((255,255,255,255))
        pygame.display.set_icon(white_icon)
    load_sprites()
    run_game(window)
    pygame.quit()

if __name__ == "__main__":
    main()
