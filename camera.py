import pygame
from config import *

NEAR = 10        # anything closer than this (or behind us) is not drawn


class Camera:
    """Turns positions in the flat 2D world into a 3D-looking view."""

    def __init__(self):
        self.position = pygame.math.Vector2()
        self.forward = pygame.math.Vector2(1, 0)
        self.right = pygame.math.Vector2(0, 1)
        self.height = 55

    def follow(self, kart, mode):
        self.forward = pygame.math.Vector2(1, 0).rotate(kart.angle)
        self.right = self.forward.rotate(90)
        behind, self.height = (0, 55) if mode == "Cockpit" else (200, 105)
        self.position = kart.position - self.forward * behind

    def to_view(self, point):
        # How far to the side, and how far ahead, is this point?
        offset = pygame.math.Vector2(point) - self.position
        return offset.dot(self.right), offset.dot(self.forward)

    def to_screen(self, side, depth, z=0):
        # The one rule of perspective: divide by depth, so far things look small
        x = WIDTH / 2 + side * FOCAL / depth
        y = HORIZON + (self.height - z) * FOCAL / depth
        return x, y

    def draw_ground_shape(self, screen, colour, corners):
        points = [self.to_view(c) for c in corners]
        visible = []
        # Cut off the part of the shape that is behind the camera
        for i, (side, depth) in enumerate(points):
            last_side, last_depth = points[i - 1]
            if (depth >= NEAR) != (last_depth >= NEAR):
                t = (NEAR - last_depth) / (depth - last_depth)
                visible.append((last_side + (side - last_side) * t, NEAR))
            if depth >= NEAR:
                visible.append((side, depth))
        if len(visible) > 2:
            pygame.draw.polygon(screen, colour, [self.to_screen(s, d) for s, d in visible])
