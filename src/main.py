"""
Team 7 - Pong
Members: Sergio Ruiz, Juan Velasquez, Davinson Lozano, Daniel Fajardo
Module: entry point and main game loop.

Scenes: menu -> game <-> pause -> menu, and game -> gameover -> menu.
Leaving a match from the pause menu (or closing the window during a match)
saves it to data/savegame.json, so the menu offers CONTINUE next time.
"""
import sys
import pygame
from config import WIDTH, HEIGHT, FPS, PADDLE_W, PADDLE_H, BALL_SIZE, BLACK, BLUE, RED
from game import Game
from opponent import BacktrackingBot
import savegame
from ui import (PixelFont, load_image, tint, draw_menu, draw_game, draw_gameover,
                draw_pause)

DIFFICULTIES = ["easy", "normal", "hard"]
PAUSE_OPTIONS = ["RESUME", "MENU"]


def read_valid_save():
    """Return the saved match summary, or None if there is no usable save."""
    save = savegame.read_save()
    if save is None or save["difficulty"] not in DIFFICULTIES:
        return None
    return save


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Pong")
    clock = pygame.time.Clock()
    big = PixelFont("PONGfont.png", scale=5)     # 80 px characters
    small = PixelFont("PONGfont.png", scale=3)   # 48 px characters

    paleta = load_image("Paleta.png", (PADDLE_W, PADDLE_H))
    sprites = {
        "left_paddle": tint(paleta, BLUE),
        "right_paddle": tint(paleta, RED),
        "ball": load_image("Pelota.png", (BALL_SIZE, BALL_SIZE)),
    }

    game, bot = Game(), BacktrackingBot.from_preset("easy")
    scene = "menu"  # menu | game | pause | gameover
    level = 0                       # difficulty chosen in the menu
    match_diff = DIFFICULTIES[0]    # difficulty of the match in progress
    save = read_valid_save()        # saved match shown in the menu, or None
    menu_sel = 0
    pause_sel = 0

    while True:
        dt = min(clock.tick(FPS) / 1000, 0.05)
        options = ["CONTINUE", "NEW GAME"] if save else ["PLAY!"]
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                if scene in ("game", "pause"):
                    savegame.save_game(game, match_diff)    # do not lose the match
                pygame.quit(); sys.exit()
            if e.type != pygame.KEYDOWN:
                continue
            confirm = e.key in (pygame.K_RETURN, pygame.K_SPACE)

            if scene == "menu":
                if e.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                elif e.key in (pygame.K_LEFT, pygame.K_a):
                    level = (level - 1) % len(DIFFICULTIES)
                elif e.key in (pygame.K_RIGHT, pygame.K_d):
                    level = (level + 1) % len(DIFFICULTIES)
                elif e.key in (pygame.K_UP, pygame.K_w):
                    menu_sel = (menu_sel - 1) % len(options)
                elif e.key in (pygame.K_DOWN, pygame.K_s):
                    menu_sel = (menu_sel + 1) % len(options)
                elif confirm:
                    if options[menu_sel] == "CONTINUE":
                        loaded = savegame.load_into(game)
                        if loaded in DIFFICULTIES:
                            match_diff = loaded
                            bot = BacktrackingBot.from_preset(match_diff)
                            scene, pause_sel = "pause", 0   # let the player get ready
                        else:                                # corrupt save: ignore it
                            savegame.delete_save()
                            save, menu_sel = None, 0
                    else:
                        match_diff = DIFFICULTIES[level]
                        bot = BacktrackingBot.from_preset(match_diff)
                        game.reset()
                        scene = "game"

            elif scene == "game":
                if e.key in (pygame.K_ESCAPE, pygame.K_p):
                    scene, pause_sel = "pause", 0

            elif scene == "pause":
                if e.key in (pygame.K_ESCAPE, pygame.K_p):
                    scene = "game"
                elif e.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                    pause_sel = (pause_sel + 1) % len(PAUSE_OPTIONS)
                elif confirm:
                    if PAUSE_OPTIONS[pause_sel] == "RESUME":
                        scene = "game"
                    else:                                    # MENU: save and leave the match
                        savegame.save_game(game, match_diff)
                        save, menu_sel = read_valid_save(), 0
                        scene = "menu"

            elif scene == "gameover":
                if e.key in (pygame.K_ESCAPE, pygame.K_m):
                    scene, menu_sel = "menu", 0
                elif confirm:
                    bot = BacktrackingBot.from_preset(match_diff)
                    game.reset()
                    scene = "game"

        screen.fill(BLACK)
        if scene == "menu":
            if options[menu_sel] == "CONTINUE":
                hint = "%d - %d  %s" % (save["score_left"], save["score_right"],
                                        save["difficulty"])
            else:
                hint = "\u2190 " + DIFFICULTIES[level] + " \u2192"
            draw_menu(screen, big, small, options, menu_sel, hint)
        elif scene == "game":
            keys = pygame.key.get_pressed()
            p_dir = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
            game.update(dt, p_dir, bot.decide(game))
            draw_game(screen, game, big, small, sprites)
            if game.state == "gameover":
                savegame.delete_save()          # a finished match cannot be continued
                save = None
                scene = "gameover"
        elif scene == "pause":
            draw_game(screen, game, big, small, sprites)
            draw_pause(screen, big, small, PAUSE_OPTIONS, pause_sel)
        else:
            draw_game(screen, game, big, small, sprites)
            draw_gameover(screen, game, big, small)
        pygame.display.flip()

if __name__ == "__main__":
    main()
