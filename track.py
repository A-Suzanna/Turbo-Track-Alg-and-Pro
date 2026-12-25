import math

import pygame
from config import *
from sprites import Tree

PIECES = 72      # the road is drawn as this many small pieces


class Track:
    def __init__(self, level):
        self.level = level
        self.road = level["road"]
        # a and b are the half-width and half-height of the road's centre line
        self.a = (level["width"] - self.road) / 2
        self.b = (level["height"] - self.road) / 2
        self.trees = []
        for i in range(36):
            angle = i * math.tau / 36
            self.trees.append(Tree(self.point(angle, self.road / 2 + 90)))
            if i % 2 == 0:
                self.trees.append(Tree(self.point(angle, -self.road / 2 - 90)))

    def point(self, angle, offset=0):
        # offset moves outwards (+) or inwards (-) from the middle of the road
        return pygame.math.Vector2(CENTRE[0] + (self.a + offset) * math.cos(angle),
                                   CENTRE[1] + (self.b + offset) * math.sin(angle))

    def angle_of(self, position):
        # Where around the oval is this position?
        return math.atan2((position[1] - CENTRE[1]) / self.b, (position[0] - CENTRE[0]) / self.a)

    def inside(self, position, offset):
        # Ellipse equation: (dx/a)^2 + (dy/b)^2 <= 1 means inside
        dx = (position[0] - CENTRE[0]) / (self.a + offset)
        dy = (position[1] - CENTRE[1]) / (self.b + offset)
        return dx * dx + dy * dy <= 1

    def can_drive(self, position):
        edge = self.road / 2 - 30
        return self.inside(position, edge) and not self.inside(position, -edge)

    def strip(self, i, inner, outer):
        # The four corners of one small piece of road
        start, end = i * math.tau / PIECES, (i + 1) * math.tau / PIECES
        return [self.point(start, inner), self.point(start, outer),
                self.point(end, outer), self.point(end, inner)]

    def draw(self, screen, camera):
        half = self.road / 2
        finish = PIECES // 4                  # the bottom of the oval
        for i in range(PIECES):
            shade = (95, 95, 100) if i % 2 else (88, 88, 94)
            camera.draw_ground_shape(screen, shade, self.strip(i, -half, half))
            kerb = RED if i % 2 else WHITE
            camera.draw_ground_shape(screen, kerb, self.strip(i, half - 18, half))
            camera.draw_ground_shape(screen, kerb, self.strip(i, -half, -half + 18))
            if i % 2:
                camera.draw_ground_shape(screen, WHITE, self.strip(i, -5, 5))
        for n in range(8):                    # chequered finish line
            offset = -half + n * self.road / 8
            colour = WHITE if n % 2 else BLACK
            camera.draw_ground_shape(screen, colour,
                                     self.strip(finish, offset, offset + self.road / 8))

    def draw_map(self, screen, area, dots):
        scale = area.width / 2400

        def shrink(p):
            return (area.x + p[0] * scale, area.y + p[1] * scale)

        pygame.draw.rect(screen, BLACK, area, border_radius=10)
        left = shrink(self.point(math.pi, self.road / 2))[0]
        top = shrink(self.point(math.pi * 1.5, self.road / 2))[1]
        size = ((2 * self.a + self.road) * scale, (2 * self.b + self.road) * scale)
        pygame.draw.ellipse(screen, (120, 120, 130), (left, top, *size), int(self.road * scale))
        pygame.draw.circle(screen, WHITE, shrink(self.point(math.pi / 2)), 4)
        for position, colour in dots:
            pygame.draw.circle(screen, colour, shrink(position), 5)
