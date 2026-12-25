import math

import pygame
from camera import NEAR
from config import *


class GameObject:
    """Parent of everything that stands in the world."""

    def __init__(self, position, radius):
        self.position = pygame.math.Vector2(position)
        self.radius = radius
        self.active = True

    def touches(self, other):
        return self.position.distance_to(other.position) < self.radius + other.radius

    def draw(self, screen, camera):
        side, depth = camera.to_view(self.position)
        if self.active and NEAR * 4 < depth < 2200:
            x, y = camera.to_screen(side, depth)
            self.paint(screen, x, y, FOCAL / depth)     # s: size on screen

    def paint(self, screen, x, y, s):
        pass                                            # each child replaces this


def paint_car(screen, x, y, s, colour):
    """A car seen from behind, standing on the point (x, y)."""
    def box(shade, left, top, width, height):
        pygame.draw.rect(screen, shade, (x + left * s, y + top * s, width * s, height * s),
                         border_radius=int(6 * s))

    box(BLACK, -34, -18, 16, 18)          # wheels
    box(BLACK, 18, -18, 16, 18)
    box(colour, -36, -36, 72, 26)         # body
    box(colour, -24, -56, 48, 24)         # roof
    box((150, 200, 230), -19, -52, 38, 16)
    box(YELLOW, -31, -30, 13, 8)          # rear lights
    box(YELLOW, 18, -30, 13, 8)


class Car(GameObject):
    """Parent of the player and the rivals."""

    def __init__(self, position, colour):
        super().__init__(position, 30)
        self.colour = colour
        self.progress = 0                 # angle travelled around the track

    def paint(self, screen, x, y, s):
        paint_car(screen, x, y, s, self.colour)


class PlayerKart(Car):
    def __init__(self, position):
        super().__init__(position, RED)
        self.angle = 0                    # direction in degrees
        self.speed = 0
        self.boost_timer = 0

    def boost(self):
        self.boost_timer = BOOST_TIME
        self.speed = BOOST_SPEED

    def update(self, controls, dt, turn_speed):
        if controls["gas"]:
            self.speed += ACCELERATION * dt
        elif controls["brake"]:
            self.speed -= BRAKE_POWER * dt
        elif self.speed > 0:
            self.speed = max(0, self.speed - FRICTION * dt)
        else:
            self.speed = min(0, self.speed + FRICTION * dt)

        self.boost_timer = max(0, self.boost_timer - dt)
        top_speed = BOOST_SPEED if self.boost_timer > 0 else MAX_SPEED
        self.speed = max(MAX_REVERSE, min(self.speed, top_speed))

        if self.speed != 0:               # steer only while moving
            direction = 1 if self.speed > 0 else -1
            self.angle += controls["steer"] * turn_speed * direction * dt

        self.position += pygame.math.Vector2(1, 0).rotate(self.angle) * self.speed * dt


class Rival(Car):
    """A computer opponent that follows its own lane."""

    def __init__(self, track, angle, lane, speed, colour):
        super().__init__(track.point(angle, lane), colour)
        self.angle_on_track = angle
        self.lane = lane
        self.speed = speed
        self.progress = math.pi / 2 - angle

    def update(self, track, dt):
        a, b, t = track.a + self.lane, track.b + self.lane, self.angle_on_track
        # distance to move, turned into an angle around the oval
        step = self.speed * dt / math.hypot(a * math.sin(t), b * math.cos(t))
        self.angle_on_track -= step
        self.progress += step
        self.position = track.point(self.angle_on_track, self.lane)


class Coin(GameObject):
    def __init__(self, position):
        super().__init__(position, 25)

    def hit(self, kart):
        self.active = False
        return 100

    def paint(self, screen, x, y, s):
        pygame.draw.circle(screen, ORANGE, (x, y - 30 * s), 20 * s)
        pygame.draw.circle(screen, YELLOW, (x, y - 30 * s), 14 * s)


class Obstacle(GameObject):
    def __init__(self, position):
        super().__init__(position, 25)

    def hit(self, kart):
        self.active = False
        kart.speed *= 0.3
        kart.boost_timer = 0
        return 0

    def paint(self, screen, x, y, s):
        pygame.draw.polygon(screen, ORANGE, [(x, y - 55 * s), (x - 24 * s, y), (x + 24 * s, y)])
        pygame.draw.rect(screen, WHITE, (x - 11 * s, y - 28 * s, 22 * s, 9 * s))


class BoostPad(GameObject):
    def __init__(self, position):
        super().__init__(position, 40)

    def hit(self, kart):
        kart.boost()
        return 0

    def paint(self, screen, x, y, s):
        pygame.draw.ellipse(screen, BLUE, (x - 45 * s, y - 14 * s, 90 * s, 28 * s))
        for top in (-55, -35):            # two arrows
            pygame.draw.lines(screen, BLUE, False,
                              [(x - 22 * s, y + (top + 16) * s), (x, y + top * s),
                               (x + 22 * s, y + (top + 16) * s)], max(1, int(7 * s)))


class Tree(GameObject):
    def __init__(self, position):
        super().__init__(position, 20)

    def paint(self, screen, x, y, s):
        pygame.draw.rect(screen, (110, 70, 40), (x - 8 * s, y - 40 * s, 16 * s, 40 * s))
        for bottom, width in ((35, 55), (75, 45), (115, 32)):
            pygame.draw.polygon(screen, (35, 100, 55), [(x - width * s, y - bottom * s),
                                (x + width * s, y - bottom * s), (x, y - (bottom + 70) * s)])
