# All settings live here, so the game can be tuned without touching the logic.
WIDTH, HEIGHT = 1000, 700
FPS = 60
PORT = 5050                       # port for the phone controller
CENTRE = (1200, 800)              # middle of the game world
HORIZON = 280                     # screen height where the sky meets the ground
FOCAL = 600                       # bigger = more zoomed-in camera

WHITE = (240, 240, 240)
BLACK = (20, 20, 20)
RED = (220, 50, 50)
YELLOW = (250, 210, 40)
ORANGE = (245, 130, 30)
BLUE = (50, 180, 255)
GREEN = (60, 190, 100)
PURPLE = (160, 90, 220)

ACCELERATION = 260                # world units per second, gained each second
BRAKE_POWER = 420
FRICTION = 150
MAX_SPEED = 420
MAX_REVERSE = -120
BOOST_SPEED = 600
BOOST_TIME = 1.5

LEVELS = [
    {"name": "Meadow", "width": 2200, "height": 1400, "road": 360, "rival_speed": 300,
     "cones": 3, "sky": (135, 200, 250), "ground": (70, 160, 80)},
    {"name": "Desert", "width": 2300, "height": 1100, "road": 320, "rival_speed": 330,
     "cones": 5, "sky": (250, 190, 130), "ground": (214, 180, 110)},
    {"name": "Night", "width": 1700, "height": 1500, "road": 290, "rival_speed": 350,
     "cones": 7, "sky": (20, 25, 60), "ground": (30, 70, 50)},
]

# Each setting has a list of choices. Clicking a setting moves to the next one.
OPTIONS = {
    "laps": [3, 5, 1],
    "difficulty": ["Normal", "Hard", "Easy"],
    "camera": ["Cockpit", "Chase"],
    "minimap": ["On", "Off"],
    "steering": ["Normal", "High", "Low"],
}
DIFFICULTY = {"Easy": 0.85, "Normal": 1.0, "Hard": 1.12}
TURN_SPEED = {"Low": 80, "Normal": 110, "High": 145}     # degrees per second
