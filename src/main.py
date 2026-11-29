"""
Team 7 - Pong
Members: Sergio Ruiz, Juan Velasquez, Davinson Lozano, Daniel Fajardo
Module: entry point and main game loop.
"""
import sys
import pygame
from config import WIDTH, HEIGHT, FPS, PADDLE_W, PADDLE_H, BALL_SIZE, BLACK, BLUE, RED
from game import Game
from opponent import BacktrackingBot
from ui import PixelFont, load_image, tint, draw_menu, draw_game, draw_gameover

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Pong")
    clock = pygame.time.Clock()
    big = PixelFont("PONGfont.png", scale=5)      # letras de 80 px
    small = PixelFont("PONGfont.png", scale=3)    # letras de 48 px

    paleta = load_image("Paleta.png", (PADDLE_W, PADDLE_H))
    sprites = {
        "left_paddle": tint(paleta, BLUE),
        "right_paddle": tint(paleta, RED),
        "ball": load_image("Pelota.png", (BALL_SIZE, BALL_SIZE)),
    }

    game, bot = Game(), BacktrackingBot.from_preset("normal")
    scene = "menu"  # menu | game | gameover

    while True:
        dt = min(clock.tick(FPS) / 1000, 0.05)
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE):
                if scene in ("menu", "gameover"):
                    game.reset()
                    scene = "game"

        screen.fill(BLACK)
        if scene == "menu":
            draw_menu(screen, big, small)
        elif scene == "game":
            keys = pygame.key.get_pressed()
            p_dir = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
            game.update(dt, p_dir, bot.decide(game))
            draw_game(screen, game, big, small, sprites)
            if game.state == "gameover":
                scene = "gameover"
        else:
            draw_game(screen, game, big, small, sprites)
            draw_gameover(screen, game, big, small)
        pygame.display.flip()

if __name__ == "__main__":
    main()