import pygame
from config import *


def inside_ellipse(point, rect):
    # The result is 1 or less when the point is inside the oval
    dx = (point[0] - rect.centerx) / (rect.width / 2)
    dy = (point[1] - rect.centery) / (rect.height / 2)
    return dx * dx + dy * dy <= 1


class Track:
    def __init__(self):
        self.outer = pygame.Rect(60, 60, 880, 580)
        self.inner = pygame.Rect(230, 210, 540, 280)

    def on_road(self, point):
        return inside_ellipse(point, self.outer) and not inside_ellipse(point, self.inner)

    def draw(self, screen):
        pygame.draw.ellipse(screen, ROAD, self.outer)
        pygame.draw.ellipse(screen, GRASS, self.inner)
        pygame.draw.line(screen, WHITE, (500, self.inner.bottom), (500, self.outer.bottom), 8)