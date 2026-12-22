import pygame
from config import *
from sprites import Kart


def read_keyboard():
    # Turns key presses into a simple dictionary.
    # Later the phone controller will produce this same dictionary.
    keys = pygame.key.get_pressed()
    return {
        "gas": keys[pygame.K_UP],
        "brake": keys[pygame.K_DOWN],
        "steer": keys[pygame.K_RIGHT] - keys[pygame.K_LEFT],  # -1, 0 or 1
    }


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Turbo Track")
    clock = pygame.time.Clock()
    track = Track()
    kart = Kart(450, 565)

    running = True
    while running:                       # the game loop
        dt = clock.tick(FPS) / 1000      # seconds since the last frame

        for event in pygame.event.get():  # input
            if event.type == pygame.QUIT:
                running = False

        kart.update(read_keyboard(), dt)  # update

        screen.fill(GRASS)                # draw
        kart.draw(screen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
