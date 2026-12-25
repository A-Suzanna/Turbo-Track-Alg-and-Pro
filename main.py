import json
import math
import os

import pygame

from camera import Camera
from config import *
from server import phone_controls, start_server
from sprites import BoostPad, Coin, Obstacle, PlayerKart, Rival
from track import Track
from ui import Button, draw_dashboard, write

SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "save.json")


def load_save():
    data = {"settings": {name: choices[0] for name, choices in OPTIONS.items()},
            "best": [0] * len(LEVELS)}
    try:
        with open(SAVE_FILE) as f:
            data.update(json.load(f))
    except (OSError, ValueError):
        pass                              # first time playing
    return data


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Turbo Track")
        self.clock = pygame.time.Clock()
        self.camera = Camera()
        self.data = load_save()
        self.settings = self.data["settings"]
        self.address = start_server()
        self.level = 0
        self.running = True
        self.phone_start_was_down = False
        self.steer = 0
        self.new_race()
        self.state = "menu"               # menu, settings, racing or results

    def new_race(self):
        level = LEVELS[self.level]
        self.track = Track(level)
        self.kart = PlayerKart(self.track.point(math.pi / 2 + 0.1, 0))
        self.kart.progress = -0.1         # just behind the finish line
        self.last_angle = self.track.angle_of(self.kart.position)
        speed = level["rival_speed"] * DIFFICULTY[self.settings["difficulty"]]
        lane = level["road"] / 4
        self.rivals = [Rival(self.track, math.pi / 2 - 0.05, -lane, speed, BLUE),
                       Rival(self.track, math.pi / 2 - 0.14, lane, speed + 20, GREEN),
                       Rival(self.track, math.pi / 2 - 0.23, 0, speed + 40, PURPLE)]
        self.countdown = 3
        self.time = 0
        self.score = 0
        self.place = 1
        self.place_items()
        self.state = "racing"

    def place_items(self):
        t, side = self.track, self.track.road / 4
        self.items = [BoostPad(t.point(0.9, 0)), BoostPad(t.point(-2.2, 0))]
        for i in range(12):
            self.items.append(Coin(t.point(0.5 - i * 0.52, side * (i % 3 - 1))))
        for i in range(LEVELS[self.level]["cones"]):
            angle = -0.3 - i * math.tau / LEVELS[self.level]["cones"]
            self.items.append(Obstacle(t.point(angle, side if i % 2 else -side)))

    # ---------- menus ----------
    def buttons(self):
        if self.state == "menu":
            return [Button("START RACE", 270, self.new_race),
                    Button(f"Level {self.level + 1}: {LEVELS[self.level]['name']}", 335, self.next_level),
                    Button("Settings", 400, lambda: self.go_to("settings")),
                    Button("Quit", 465, self.quit)]
        if self.state == "settings":
            buttons = [Button(f"{name.title()}: {self.settings[name]}", 210 + i * 62,
                              lambda name=name: self.change(name))
                       for i, name in enumerate(OPTIONS)]
            return buttons + [Button("Back", 210 + len(OPTIONS) * 62, lambda: self.go_to("menu"))]
        if self.state == "results":
            buttons = [Button("Race again", 410, self.new_race)]
            if self.level < len(LEVELS) - 1:
                buttons.insert(0, Button("Next level", 345, self.race_next_level))
            return buttons + [Button("Main menu", 475, lambda: self.go_to("menu"))]
        return []

    def go_to(self, state):
        self.state = state

    def quit(self):
        self.running = False

    def next_level(self):
        self.level = (self.level + 1) % len(LEVELS)
        self.new_race()                   # load the new track for the preview
        self.state = "menu"

    def race_next_level(self):
        self.level += 1
        self.new_race()

    def change(self, name):
        choices = OPTIONS[name]
        self.settings[name] = choices[(choices.index(self.settings[name]) + 1) % len(choices)]
        self.save()

    def save(self):
        with open(SAVE_FILE, "w") as f:
            json.dump(self.data, f)

    # ---------- racing ----------
    def read_controls(self):
        keys = pygame.key.get_pressed()
        steer = keys[pygame.K_RIGHT] - keys[pygame.K_LEFT] + phone_controls["steer"]
        return {"gas": keys[pygame.K_UP] or phone_controls["gas"],
                "brake": keys[pygame.K_DOWN] or phone_controls["brake"],
                "steer": max(-1, min(1, steer))}

    def update(self, dt):
        controls = self.read_controls()
        self.steer = controls["steer"]
        if self.countdown > 0:
            self.countdown -= dt
            return

        self.time += dt
        old_position = self.kart.position.copy()
        self.kart.update(controls, dt, TURN_SPEED[self.settings["steering"]])
        if not self.track.can_drive(self.kart.position):          # hit a wall
            self.kart.position = old_position
            self.kart.speed *= 0.5

        for rival in self.rivals:
            rival.update(self.track, dt)
            if self.kart.touches(rival):                          # bumped a rival
                self.kart.position = old_position
                self.kart.speed *= 0.6

        for item in self.items:
            if item.active and self.kart.touches(item):
                self.score += item.hit(self.kart)

        self.update_progress()

    def update_progress(self):
        angle = self.track.angle_of(self.kart.position)
        # How far did we move? Kept between -180 and +180 degrees.
        step = (self.last_angle - angle + math.pi) % math.tau - math.pi
        self.last_angle = angle
        old_lap = self.lap()
        self.kart.progress += step        # driving backwards takes progress away
        self.place = 1 + sum(r.progress > self.kart.progress for r in self.rivals)
        if self.kart.progress >= self.settings["laps"] * math.tau:
            self.finish()
        elif self.lap() > old_lap:
            self.place_items()

    def lap(self):
        return max(1, int(self.kart.progress // math.tau) + 1)

    def finish(self):
        self.state = "results"
        place_bonus = [1000, 600, 300, 100][self.place - 1]
        self.score += place_bonus + max(0, 3000 - int(self.time * 30))
        self.data["best"][self.level] = max(self.data["best"][self.level], self.score)
        self.save()

    # ---------- drawing ----------
    def draw_world(self):
        level = LEVELS[self.level]
        self.camera.follow(self.kart, self.settings["camera"])
        self.screen.fill(level["sky"])
        pygame.draw.rect(self.screen, level["ground"], (0, HORIZON, WIDTH, HEIGHT - HORIZON))
        self.track.draw(self.screen, self.camera)

        things = self.track.trees + self.items + self.rivals
        if self.settings["camera"] == "Chase":
            things = things + [self.kart]
        # Draw the farthest first, so nearer things cover them
        things = sorted(things, key=lambda o: self.camera.to_view(o.position)[1], reverse=True)
        for thing in things:
            thing.draw(self.screen, self.camera)

        if self.settings["camera"] == "Cockpit":
            draw_dashboard(self.screen, self.kart, self.steer)

    def draw_hud(self):
        lap = min(self.lap(), self.settings["laps"])
        pygame.draw.rect(self.screen, BLACK, (15, 15, 230, 130), border_radius=10)
        for i, text in enumerate([f"Lap {lap}/{self.settings['laps']}",
                                  f"Position {self.place}/{len(self.rivals) + 1}",
                                  f"Time {self.time:.1f}s", f"Score {self.score}"]):
            write(self.screen, text, 130, 35 + i * 30, 34)
        if self.settings["minimap"] == "On":
            dots = [(r.position, r.colour) for r in self.rivals] + [(self.kart.position, RED)]
            self.track.draw_map(self.screen, pygame.Rect(745, 15, 240, 165), dots)
        if self.countdown > 0:
            write(self.screen, math.ceil(self.countdown), WIDTH / 2, 230, 180, YELLOW)

    def draw(self):
        self.draw_world()
        if self.state == "racing":
            self.draw_hud()
        else:
            shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 150))
            self.screen.blit(shade, (0, 0))
            title = {"menu": "TURBO TRACK", "settings": "SETTINGS",
                     "results": f"YOU FINISHED {self.place} OF 4"}[self.state]
            write(self.screen, title, WIDTH / 2, 130, 90, YELLOW)
        if self.state == "menu":
            write(self.screen, f"Best score on this level: {self.data['best'][self.level]}",
                  WIDTH / 2, 535)
            write(self.screen, f"Phone controller: {self.address}", WIDTH / 2, 580)
        if self.state == "results":
            write(self.screen, f"Time {self.time:.1f}s    Score {self.score}", WIDTH / 2, 220, 44)
            write(self.screen, f"Best {self.data['best'][self.level]}", WIDTH / 2, 265)
        for button in self.buttons():
            button.draw(self.screen)
        pygame.display.flip()

    # ---------- main loop ----------
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.go_to("menu")
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self.press_start()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for button in self.buttons():
                    if button.rect.collidepoint(event.pos):
                        button.action()
                        break
        down = phone_controls["start"]
        if down and not self.phone_start_was_down:     # react once per tap
            self.press_start()
        self.phone_start_was_down = down

    def press_start(self):
        buttons = self.buttons()
        if buttons and self.state != "settings":
            buttons[0].action()           # SPACE presses the top button

    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, 0.05)
            self.handle_events()
            if self.state == "racing":
                self.update(dt)
            self.draw()
        pygame.quit()


if __name__ == "__main__":
    Game().run()
