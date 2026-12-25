import math

import pygame
from config import *


def write(screen, text, x, y, size=36, colour=WHITE):
    image = pygame.font.Font(None, size).render(str(text), True, colour)
    screen.blit(image, image.get_rect(center=(x, y)))


class Button:
    def __init__(self, text, y, action):
        self.text = text
        self.action = action              # the function to run when clicked
        self.rect = pygame.Rect(0, 0, 340, 54)
        self.rect.center = (WIDTH / 2, y)

    def draw(self, screen):
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(screen, ORANGE if hover else (50, 60, 90), self.rect, border_radius=14)
        write(screen, self.text, *self.rect.center)


def draw_dashboard(screen, kart, steer):
    pygame.draw.polygon(screen, (30, 32, 40), [(0, 700), (0, 590), (220, 540),
                                                (780, 540), (1000, 590), (1000, 700)])
    # Speedometer
    pygame.draw.circle(screen, BLACK, (220, 630), 58)
    needle = math.radians(150 + abs(kart.speed) / BOOST_SPEED * 240)
    pygame.draw.line(screen, RED, (220, 630),
                     (220 + 48 * math.cos(needle), 630 + 48 * math.sin(needle)), 4)
    write(screen, int(abs(kart.speed) / 3), 220, 660, 30)
    # Steering wheel: the spokes turn with the player's steering
    centre = pygame.math.Vector2(500, 690)
    pygame.draw.circle(screen, BLACK, centre, 150, 30)
    for spoke in (180, 0, 90):
        end = centre + pygame.math.Vector2(130, 0).rotate(spoke + steer * 60)
        pygame.draw.line(screen, BLACK, centre, end, 24)
    pygame.draw.circle(screen, RED, centre, 36)
