
import pygame
import random
import json
import os
import sys

pygame.init()

# ---------------- CONFIGURATION ----------------
WIDTH, HEIGHT = 600, 750
FPS = 60
ROAD_LEFT = 100
ROAD_RIGHT = 500
LANES = [165, 300, 435]
FINISH_DISTANCE = 3000

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS 3 - Racer Game")
clock = pygame.time.Clock()

FONT = pygame.font.SysFont("arial", 25, bold=True)
BIG = pygame.font.SysFont("arial", 48, bold=True)
SMALL = pygame.font.SysFont("arial", 18)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (90, 90, 90)
GREEN = (30, 170, 60)
RED = (220, 40, 40)
YELLOW = (255, 220, 0)
BLUE = (40, 120, 255)

LEADERBOARD_FILE = "leaderboard.json"
SETTINGS_FILE = "settings.json"

DEFAULT_SETTINGS = {
    "sound": True,
    "car_color": "red",
    "difficulty": "Normal"
}

CAR_COLORS = {
    "red": (220, 30, 30),
    "blue": (30, 100, 240),
    "green": (30, 190, 70),
    "yellow": (240, 210, 20)
}

# ---------------- PERSISTENCE ----------------
def load_json(filename, default):
    try:
        with open(filename, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default.copy()

def save_json(filename, data):
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)

settings = load_json(SETTINGS_FILE, DEFAULT_SETTINGS)
leaderboard = load_json(LEADERBOARD_FILE, [])

def save_score(name, score, distance):
    global leaderboard

    leaderboard.append({
        "name": name,
        "score": int(score),
        "distance": int(distance)
    })

    leaderboard.sort(key=lambda x: x["score"], reverse=True)
    leaderboard = leaderboard[:10]

    save_json(LEADERBOARD_FILE, leaderboard)

# ---------------- GAME OBJECTS ----------------
class Car:
    def __init__(self, x, y, color):
        self.rect = pygame.Rect(x - 20, y - 35, 40, 70)
        self.color = color
        self.speed = 5

    def move(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.rect.y += self.speed

        self.rect.clamp_ip(pygame.Rect(ROAD_LEFT, 0, ROAD_RIGHT-ROAD_LEFT, HEIGHT))

    def draw(self):
        pygame.draw.rect(screen, self.color, self.rect, border_radius=8)
        pygame.draw.rect(screen, WHITE,
                         (self.rect.x+8, self.rect.y+10, 24, 18))
        pygame.draw.rect(screen, BLACK,
                         (self.rect.x+5, self.rect.y+52, 30, 8))

class Object:
    def __init__(self, lane, kind, y=-80):
        self.lane = lane
        self.kind = kind
        self.rect = pygame.Rect(LANES[lane]-23, y, 46, 55)
        self.value = 0

        if kind == "coin":
            self.value = random.choice([1, 2, 5])

    def draw(self):
        colors = {
            "traffic": RED,
            "barrier": (180, 80, 20),
            "oil": BLACK,
            "pothole": (45, 35, 30),
            "nitro": BLUE,
            "shield": (0, 220, 220),
            "repair": GREEN,
            "coin": YELLOW,
            "bump": (180, 180, 180)
        }

        color = colors.get(self.kind, WHITE)

        if self.kind == "coin":
            pygame.draw.circle(screen, color,
                               self.rect.center, 15)
        elif self.kind == "oil":
            pygame.draw.ellipse(screen, color, self.rect)
        else:
            pygame.draw.rect(screen, color, self.rect,
                             border_radius=7)

        label = {
            "nitro": "N",
            "shield": "S",
            "repair": "R",
            "coin": str(self.value),
            "traffic": "!",
            "barrier": "X",
            "oil": "",
            "pothole": "",
            "bump": ""
        }.get(self.kind, "")

        if label:
            text = SMALL.render(label, True, WHITE)
            screen.blit(text, text.get_rect(center=self.rect.center))

# ---------------- UI HELPERS ----------------
def draw_text(text, font, color, x, y, center=True):
    surface = font.render(str(text), True, color)
    rect = surface.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(surface, rect)

def button(text, y):
    rect = pygame.Rect(180, y, 240, 55)
    pygame.draw.rect(screen, (50, 90, 150), rect,
                     border_radius=10)
    draw_text(text, FONT, WHITE, rect.centerx, rect.centery)
    return rect

def draw_road(scroll):
    screen.fill((30, 140, 40))

    pygame.draw.rect(screen, GRAY,
                     (ROAD_LEFT, 0, ROAD_RIGHT-ROAD_LEFT, HEIGHT))

    pygame.draw.line(screen, WHITE,
                     (ROAD_LEFT, 0), (ROAD_LEFT, HEIGHT), 5)
    pygame.draw.line(screen, WHITE,
                     (ROAD_RIGHT, 0), (ROAD_RIGHT, HEIGHT), 5)

    for x in [233, 367]:
        for y in range(-80, HEIGHT, 100):
            yy = (y + scroll) % (HEIGHT + 100) - 50
            pygame.draw.rect(screen, WHITE, (x-3, yy, 6, 45))

# ---------------- GAME VARIABLES ----------------
state = "menu"
username = ""
name_input = ""
objects = []
player = None

score = 0
coins = 0
distance = 0
road_scroll = 0
spawn_timer = 0
event_timer = 0

active_power = None
power_timer = 0
shield_available = False
nitro_bonus = 0
crashes = 0
saved_result = False

difficulty_speed = {
    "Easy": 4,
    "Normal": 6,
    "Hard": 8
}

# ---------------- START GAME ----------------
def start_game():
    global player, objects, score, coins, distance
    global road_scroll, spawn_timer, event_timer
    global active_power, power_timer, shield_available
    global crashes, saved_result, nitro_bonus

    color = CAR_COLORS.get(settings["car_color"], RED)

    player = Car(300, 620, color)
    objects = []

    score = 0
    coins = 0
    distance = 0
    road_scroll = 0
    spawn_timer = 0
    event_timer = 0

    active_power = None
    power_timer = 0
    shield_available = False
    crashes = 0
    nitro_bonus = 0
    saved_result = False

# ---------------- SPAWNING ----------------
def spawn_object():
    lane = random.randrange(3)

    # Avoid spawning directly on top of player
    for obj in objects:
        if obj.lane == lane and obj.rect.y < 130:
            return

    difficulty = settings["difficulty"]
    roll = random.random()

    if roll < 0.35:
        kind = "traffic"
    elif roll < 0.58:
        kind = random.choice(["barrier", "oil", "pothole"])
    elif roll < 0.80:
        kind = "coin"
    else:
        kind = random.choice(["nitro", "shield", "repair"])

    objects.append(Object(lane, kind))

# ---------------- GAME UPDATE ----------------
def update_game():
    global score, coins, distance, road_scroll
    global spawn_timer, event_timer, active_power
    global power_timer, shield_available, crashes
    global nitro_bonus, state

    keys = pygame.key.get_pressed()
    player.move(keys)

    base_speed = difficulty_speed[settings["difficulty"]]

    # Difficulty increases with distance
    progress_level = int(distance // 400)
    speed = base_speed + min(progress_level, 7)

    # Nitro effect
    if active_power == "Nitro":
        speed += 5
        power_timer -= 1
        if power_timer <= 0:
            active_power = None

    road_scroll = (road_scroll + speed) % 100

    distance += speed / 10
    score = int(distance) + coins * 10 + nitro_bonus

    # Traffic and obstacle spawning
    spawn_timer += 1
    spawn_interval = max(25, 85 - progress_level * 7)

    if spawn_timer >= spawn_interval:
        spawn_object()
        spawn_timer = 0

    # Dynamic events
    event_timer += 1
    if event_timer >= 500:
        lane = random.randrange(3)
        objects.append(Object(lane, "bump"))
        event_timer = 0

    for obj in objects[:]:
        obj.rect.y += speed

        if obj.rect.top > HEIGHT:
            objects.remove(obj)
            continue

        if player.rect.colliderect(obj.rect):

            if obj.kind == "coin":
                coins += obj.value
                score += obj.value * 10
                objects.remove(obj)
                continue

            if obj.kind in ["nitro", "shield", "repair"]:
                if active_power is None:
                    if obj.kind == "nitro":
                        active_power = "Nitro"
                        power_timer = FPS * 4
                    elif obj.kind == "shield":
                        active_power = "Shield"
                        shield_available = True
                    elif obj.kind == "repair":
                        crashes = max(0, crashes - 1)
                        active_power = "Repair"
                        power_timer = FPS * 2

                    nitro_bonus += 50
                objects.remove(obj)
                continue

            # Hazard collision
            if obj.kind in ["traffic", "barrier", "oil",
                            "pothole", "bump"]:

                if active_power == "Shield" and shield_available:
                    shield_available = False
                    active_power = None
                    objects.remove(obj)
                    continue

                if obj.kind in ["oil", "pothole", "bump"]:
                    # Slow down instead of crashing
                    player.rect.x = max(ROAD_LEFT+20,
                                        min(ROAD_RIGHT-60,
                                            player.rect.x))
                    crashes += 1
                    objects.remove(obj)

                    if crashes >= 2:
                        state = "gameover"
                    continue

                state = "gameover"
                continue

    if active_power == "Repair" and power_timer > 0:
        power_timer -= 1
        if power_timer <= 0:
            active_power = None

    if distance >= FINISH_DISTANCE:
        state = "gameover"

# ---------------- SCREENS ----------------
def menu_screen():
    screen.fill((20, 25, 45))
    draw_text("RACER GAME", BIG, YELLOW, WIDTH//2, 120)

    buttons = [
        ("PLAY", 250),
        ("LEADERBOARD", 320),
        ("SETTINGS", 390),
        ("QUIT", 460)
    ]

    for name, y in buttons:
        button(name, y)

def leaderboard_screen():
    screen.fill((20, 25, 45))
    draw_text("TOP 10 LEADERBOARD", BIG, YELLOW,
              WIDTH//2, 65)

    draw_text("RANK       NAME          SCORE       DISTANCE",
              SMALL, WHITE, WIDTH//2, 140)

    for i, entry in enumerate(leaderboard[:10]):
        text = (f"{i+1}.       {entry['name'][:12]:12}"
                f" {entry['score']:8}       {entry['distance']:5}")
        draw_text(text, SMALL, WHITE, WIDTH//2, 190+i*38)

    button("BACK", 650)

def settings_screen():
    screen.fill((20, 25, 45))
    draw_text("SETTINGS", BIG, YELLOW, WIDTH//2, 100)

    button("SOUND: " + ("ON" if settings["sound"] else "OFF"), 220)
    button("CAR: " + settings["car_color"].upper(), 300)
    button("DIFFICULTY: " + settings["difficulty"], 380)
    button("BACK", 480)

def gameover_screen():
    screen.fill((20, 25, 45))
    draw_text("GAME OVER", BIG, RED, WIDTH//2, 130)

    draw_text(f"Player: {username}", FONT, WHITE, WIDTH//2, 230)
    draw_text(f"Score: {score}", FONT, YELLOW, WIDTH//2, 280)
    draw_text(f"Coins: {coins}", FONT, WHITE, WIDTH//2, 325)
    draw_text(f"Distance: {int(distance)} m", FONT,
              WHITE, WIDTH//2, 370)

    button("RETRY", 470)
    button("MAIN MENU", 545)

def game_screen():
    draw_road(road_scroll)

    for obj in objects:
        obj.draw()

    player.draw()

    # HUD
    pygame.draw.rect(screen, BLACK, (0, 0, WIDTH, 100))
    draw_text(f"Score: {score}", SMALL, YELLOW, 90, 20)
    draw_text(f"Coins: {coins}", SMALL, WHITE, 90, 55)
    draw_text(f"Distance: {int(distance)} m", SMALL,
              WHITE, 300, 20)

    remaining = max(0, int(FINISH_DISTANCE-distance))
    draw_text(f"Finish in: {remaining} m", SMALL,
              WHITE, 300, 55)

    power = active_power if active_power else "None"

    if active_power == "Shield":
        status = "Shield: READY" if shield_available else "Shield: USED"
    elif active_power == "Nitro":
        status = f"Nitro: {power_timer//FPS + 1}s"
    elif active_power == "Repair":
        status = "Repair"
    else:
        status = "None"

    draw_text(f"Power: {status}", SMALL, YELLOW, 480, 55)

    draw_text("A/D or arrows to move", SMALL, WHITE,
              WIDTH//2, 720)

# ---------------- MAIN LOOP ----------------
running = True

while running:
    clock.tick(FPS)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            save_json(SETTINGS_FILE, settings)
            running = False

        if event.type == pygame.KEYDOWN:

            if state == "name":
                if event.key == pygame.K_RETURN and name_input.strip():
                    username = name_input.strip()[:15]
                    start_game()
                    state = "game"

                elif event.key == pygame.K_BACKSPACE:
                    name_input = name_input[:-1]

                elif event.unicode.isprintable() and len(name_input) < 15:
                    name_input += event.unicode

            elif event.key == pygame.K_ESCAPE:
                if state == "game":
                    state = "menu"
                elif state != "menu":
                    state = "menu"

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            x, y = event.pos

            if state == "menu":
                if 250 <= y <= 305:
                    name_input = ""
                    state = "name"
                elif 320 <= y <= 375:
                    state = "leaderboard"
                elif 390 <= y <= 445:
                    state = "settings"
                elif 460 <= y <= 515:
                    running = False

            elif state == "leaderboard":
                if 650 <= y <= 705:
                    state = "menu"

            elif state == "settings":
                if 220 <= y <= 275:
                    settings["sound"] = not settings["sound"]

                elif 300 <= y <= 355:
                    colors = list(CAR_COLORS.keys())
                    i = colors.index(settings["car_color"])
                    settings["car_color"] = colors[(i+1) % len(colors)]

                elif 380 <= y <= 435:
                    difficulties = ["Easy", "Normal", "Hard"]
                    i = difficulties.index(settings["difficulty"])
                    settings["difficulty"] = difficulties[(i+1) % 3]

                elif 480 <= y <= 535:
                    state = "menu"

                save_json(SETTINGS_FILE, settings)

            elif state == "gameover":
                if 470 <= y <= 525:
                    start_game()
                    state = "game"

                elif 545 <= y <= 600:
                    state = "menu"

    # Draw appropriate screen
    if state == "menu":
        menu_screen()

    elif state == "name":
        screen.fill((20, 25, 45))
        draw_text("ENTER YOUR NAME", BIG, YELLOW,
                  WIDTH//2, 230)
        pygame.draw.rect(screen, WHITE, (130, 330, 340, 55), 2)
        draw_text(name_input + "|", FONT, WHITE,
                  WIDTH//2, 357)
        draw_text("Press ENTER to start", SMALL,
                  WHITE, WIDTH//2, 430)

    elif state == "game":
        update_game()
        game_screen()

    elif state == "gameover":
        if not saved_result:
            save_score(username, score, distance)
            saved_result = True
        gameover_screen()

    elif state == "leaderboard":
        leaderboard_screen()

    elif state == "settings":
        settings_screen()

    pygame.display.flip()

pygame.quit()
sys.exit()
