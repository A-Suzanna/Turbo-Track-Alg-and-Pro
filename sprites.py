import pygame
from config import *


class Kart:
    def __init__(self, x, y):
        self.position = pygame.math.Vector2(x, y)
        self.angle = 0       # 0 = facing right
        self.speed = 0

        # Draw the kart once; we rotate a copy of this every frame
        self.image = pygame.Surface((44, 26), pygame.SRCALPHA)
        self.image.fill(KART_RED)
        pygame.draw.rect(self.image, BLACK, (30, 4, 8, 18))  # windscreen = front

    def update(self, controls, dt, on_road):
        # 1. Change speed
        if controls["gas"]:
            self.speed += ACCELERATION * dt
        elif controls["brake"]:
            self.speed -= BRAKE_POWER * dt
        elif self.speed > 0:
            self.speed = max(0, self.speed - FRICTION * dt)
        else:
            self.speed = min(0, self.speed + FRICTION * dt)
            top_speed = MAX_SPEED if on_road else GRASS_MAX_SPEED
            self.speed = max(MAX_REVERSE, min(self.speed, top_speed))

        # 2. Steer (only while moving; flipped when reversing)
        if self.speed != 0:
            direction = 1 if self.speed > 0 else -1
            self.angle += controls["steer"] * TURN_SPEED * direction * dt

        # 3. Move in the direction the kart is facing
        heading = pygame.math.Vector2(1, 0).rotate(self.angle)
        self.position += heading * self.speed * dt

        # 4. Stay inside the window
        self.position.x = max(0, min(self.position.x, WIDTH))
        self.position.y = max(0, min(self.position.y, HEIGHT))

    def draw(self, screen):
        # pygame rotates anticlockwise, so we use a negative angle
        rotated = pygame.transform.rotate(self.image, -self.angle)
        screen.blit(rotated, rotated.get_rect(center=self.position))
