"""
Team 7 - Pong
Members: Sergio Ruiz, Juan Velasquez, Davinson Lozano, Daniel Fajardo
Module: visual resources (pixel font, sprites) and drawing functions.
"""
import os
import pygame
from config import WIDTH, HEIGHT, WHITE

# Folder with PNG images (src/assets).
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

# Character order in PONGfont.png (8 characters per row).
CHAR_ORDER = (
    "ABCDEFGH"
    "IJKLMNOP"
    "QRSTUVWX"
    "YZ123456"
    "7890,.-_"
    "@/*+%'#!"
    "¡?¿\\&\":;"  # \\ escapes the backslash inside the string
    "=←↓→↑|()"
)



def load_image(name, size=None):
    """Load an image from assets/ and optionally scale it to size (w, h)."""
    img = pygame.image.load(os.path.join(ASSETS_DIR, name)).convert_alpha()
    if size is not None:
        img = pygame.transform.scale(img, size)
    return img


def tint(img, color):
    """Return a copy of img multiplied by an (R, G, B) color."""
    copy = img.copy()
    copy.fill(color + (255,), special_flags=pygame.BLEND_RGBA_MULT)
    return copy


def draw_text(screen, font, text, center):
    """Draw text centered at the given (x, y) position."""
    img = font.render(text)
    screen.blit(img, img.get_rect(center=center))


def draw_options(screen, small, options, selected, first_y, step=75):
    """Draw a vertical list of options; the selected one is underlined."""
    for i, text in enumerate(options):
        y = first_y + i * step
        draw_text(screen, small, text, (WIDTH // 2, y))
        if i == selected:
            half = len(text) * small.width // 2
            pygame.draw.line(screen, WHITE, (WIDTH // 2 - half, y + 34),
                             (WIDTH // 2 + half, y + 34), 2)


def draw_menu(screen, big, small, options, selected, hint):
    """Draw the main menu: title, options (PLAY! or CONTINUE / NEW GAME) and a hint line.

    hint is the text of the bottom line (the difficulty selector, or the
    score and difficulty of the saved match)."""
    draw_text(screen, big, "PONG", (WIDTH // 2, 200))
    draw_options(screen, small, options, selected, 365)
    draw_text(screen, small, "ENTER", (WIDTH // 2, 540))
    draw_text(screen, small, hint, (WIDTH // 2, 650))

def draw_game(screen, game, big, small, sprites):
    """Draw the court, paddles, ball and score."""
    pygame.draw.rect(screen, WHITE, (WIDTH // 2 - 2, 0, 5, HEIGHT))
    screen.blit(sprites["left_paddle"], game.left.rect)
    screen.blit(sprites["right_paddle"], game.right.rect)
    screen.blit(sprites["ball"], game.ball.rect)
    draw_text(screen, big, str(game.score["left"]), (250, 45))
    draw_text(screen, big, str(game.score["right"]), (775, 45))
    draw_text(screen, small, "AI", (975, 38))


def draw_gameover(screen, game, big, small):
    """Draw the winner message over the final game screen."""
    msg = "YOU WIN" if game.winner == "left" else "AI WINS"
    draw_text(screen, big, msg, (WIDTH // 2, 300))
    draw_text(screen, small, "ENTER", (WIDTH // 2, 450))
    draw_text(screen, small, "M: MENU", (WIDTH // 2, 540))

def draw_pause(screen, big, small, options, selected):
    """Draw the pause menu over the (already drawn) game screen."""
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    screen.blit(overlay, (0, 0))
    draw_text(screen, big, "PAUSED", (WIDTH // 2, 250))
    draw_options(screen, small, options, selected, 420)

class PixelFont:
    """Render text using a spritesheet image as the font."""

    def __init__(self, name, scale=4, cell=16, columns=8):
        sheet = load_image(name)
        self.width = cell * scale
        self.glyphs = {}
        for i, ch in enumerate(CHAR_ORDER):
            x = (i % columns) * cell
            y = (i // columns) * cell
            glyph = sheet.subsurface((x, y, cell, cell))
            self.glyphs[ch] = pygame.transform.scale(glyph, (self.width, self.width))

    def render(self, text, color=(255, 255, 255)):
        """Return a Surface with the text drawn in the given color."""
        text = text.upper()
        surface = pygame.Surface((len(text) * self.width, self.width), pygame.SRCALPHA)
        for i, ch in enumerate(text):
            if ch in self.glyphs:
                surface.blit(self.glyphs[ch], (i * self.width, 0))
        if color != (255, 255, 255):
            surface = tint(surface, color)
        return surface