import pygame
import random
import math

pygame.init()

WIDTH, HEIGHT = 900, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Practice 11 - Racer, Snake, Paint")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 32)
small_font = pygame.font.SysFont(None, 24)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 50, 50)
GREEN = (40, 180, 60)
BLUE = (50, 100, 220)
YELLOW = (240, 220, 40)
PURPLE = (170, 70, 200)
ORANGE = (255, 140, 30)
GRAY = (120, 120, 120)


def text(msg, x, y, color=BLACK, font_obj=font):
    screen.blit(font_obj.render(msg, True, color), (x, y))


def menu():
    screen.fill(WHITE)
    text("Practice 11", 350, 120)
    text("1 - Racer", 350, 210)
    text("2 - Snake", 350, 270)
    text("3 - Paint", 350, 330)
    text("ESC - Exit / return to menu", 280, 420, GRAY, small_font)
    pygame.display.flip()


# ---------------- RACER ----------------
def racer():
    road_x, road_w = 250, 400
    player = pygame.Rect(road_x + road_w // 2 - 25, HEIGHT - 100, 50, 80)
    enemies = []
    coins = []
    score = 0
    speed = 5
    spawn_enemy = 0
    spawn_coin = 0
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return True

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player.left > road_x:
            player.x -= 6
        if keys[pygame.K_RIGHT] and player.right < road_x + road_w:
            player.x += 6

        spawn_enemy += 1
        spawn_coin += 1
        if spawn_enemy > max(20, 60 - speed * 3):
            enemies.append(pygame.Rect(random.randint(road_x, road_x + road_w - 50), -90, 50, 80))
            spawn_enemy = 0

        # Coins have different values and colors.
        if spawn_coin > 45:
            value = random.choice([1, 1, 2, 3, 5])
            color = {1: YELLOW, 2: ORANGE, 3: BLUE, 5: PURPLE}[value]
            coins.append({"rect": pygame.Rect(random.randint(road_x + 10, road_x + road_w - 40), -30, 30, 30),
                         "value": value, "color": color})
            spawn_coin = 0

        for enemy in enemies[:]:
            enemy.y += speed
            if enemy.top > HEIGHT:
                enemies.remove(enemy)
            if player.colliderect(enemy):
                running = False

        for coin in coins[:]:
            coin["rect"].y += speed
            if coin["rect"].top > HEIGHT:
                coins.remove(coin)
            elif player.colliderect(coin["rect"]):
                score += coin["value"]
                coins.remove(coin)
                # Increase enemy speed after every 5 collected coin points.
                speed = 5 + score // 5

        screen.fill(GREEN)
        pygame.draw.rect(screen, GRAY, (road_x, 0, road_w, HEIGHT))
        pygame.draw.line(screen, WHITE, (road_x + road_w // 2, 0), (road_x + road_w // 2, HEIGHT), 5)
        pygame.draw.rect(screen, BLUE, player)
        for enemy in enemies:
            pygame.draw.rect(screen, RED, enemy)
        for coin in coins:
            pygame.draw.circle(screen, coin["color"], coin["rect"].center, 15)
            text(str(coin["value"]), coin["rect"].x + 8, coin["rect"].y + 5, BLACK, small_font)
        text(f"Coins: {score}", 20, 20)
        text(f"Speed: {speed}", 20, 55)
        pygame.display.flip()
        clock.tick(60)

    screen.fill(WHITE)
    text("Game Over!", 370, 250)
    text(f"Coins collected: {score}", 330, 300)
    text("Press any key to return", 320, 360, GRAY, small_font)
    pygame.display.flip()
    wait_for_key()
    return True


# ---------------- SNAKE ----------------
def snake_game():
    cell = 20
    cols, rows = WIDTH // cell, HEIGHT // cell
    snake = [(cols // 2, rows // 2), (cols // 2 - 1, rows // 2), (cols // 2 - 2, rows // 2)]
    direction = (1, 0)
    foods = []
    score = 0
    last_move = pygame.time.get_ticks()
    move_delay = 140
    running = True

    def create_food():
        # Food values have different probabilities, sizes and colors.
        value = random.choice([1, 1, 1, 2, 3, 5])
        color = {1: RED, 2: ORANGE, 3: BLUE, 5: PURPLE}[value]
        available = [(x, y) for x in range(cols) for y in range(rows) if (x, y) not in snake]
        if available:
            pos = random.choice(available)
            foods.append({"pos": pos, "value": value, "color": color,
                         "expires": pygame.time.get_ticks() + 5000})

    create_food()
    create_food()

    while running:
        now = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return True
                # Prevent turning directly backwards.
                if event.key == pygame.K_UP and direction != (0, 1):
                    direction = (0, -1)
                elif event.key == pygame.K_DOWN and direction != (0, -1):
                    direction = (0, 1)
                elif event.key == pygame.K_LEFT and direction != (1, 0):
                    direction = (-1, 0)
                elif event.key == pygame.K_RIGHT and direction != (-1, 0):
                    direction = (1, 0)

        # Remove food when its timer expires.
        foods = [f for f in foods if now < f["expires"]]
        if len(foods) < 2:
            create_food()

        if now - last_move >= move_delay:
            last_move = now
            head = (snake[0][0] + direction[0], snake[0][1] + direction[1])
            # Game ends when snake hits the wall or itself.
            if head[0] < 0 or head[0] >= cols or head[1] < 0 or head[1] >= rows or head in snake:
                running = False
            else:
                snake.insert(0, head)
                ate = next((f for f in foods if f["pos"] == head), None)
                if ate:
                    score += ate["value"]
                    foods.remove(ate)
                    # Score makes the snake move faster.
                    move_delay = max(65, 140 - score * 3)
                else:
                    snake.pop()

        screen.fill(WHITE)
        for food in foods:
            x, y = food["pos"]
            pygame.draw.rect(screen, food["color"], (x * cell, y * cell, cell, cell))
            text(str(food["value"]), x * cell + 4, y * cell + 2, WHITE, small_font)
        for i, part in enumerate(snake):
            pygame.draw.rect(screen, GREEN if i == 0 else BLUE, (part[0] * cell, part[1] * cell, cell, cell))
        text(f"Score: {score}", 10, 10)
        text("Food disappears in 5 seconds", 10, 45, GRAY, small_font)
        pygame.display.flip()
        clock.tick(60)

    screen.fill(WHITE)
    text("Game Over!", 370, 250)
    text(f"Score: {score}", 380, 300)
    text("Press any key to return", 320, 360, GRAY, small_font)
    pygame.display.flip()
    wait_for_key()
    return True


# ---------------- PAINT ----------------
def paint():
    canvas = pygame.Surface((WIDTH, HEIGHT))
    canvas.fill(WHITE)
    drawing = False
    start_pos = None
    last_pos = None
    tool = "pencil"
    color = BLACK
    brush = 5
    shape_tools = ["square", "right_triangle", "equilateral", "rhombus"]
    palette = [BLACK, RED, GREEN, BLUE, YELLOW, PURPLE, ORANGE]
    running = True

    while running:
        screen.blit(canvas, (0, 0))
        # Toolbar is drawn at the bottom so the drawing area remains clear.
        pygame.draw.rect(screen, (220, 220, 220), (0, HEIGHT - 60, WIDTH, 60))
        text("Pencil(P)  Square(1)  Right triangle(2)  Equilateral(3)  Rhombus(4)  Eraser(E)", 10, HEIGHT - 55, BLACK, small_font)
        text("Colors: click circles | Brush +/- | ESC menu | S save", 10, HEIGHT - 30, BLACK, small_font)
        for i, c in enumerate(palette):
            pygame.draw.circle(screen, c, (30 + i * 45, HEIGHT - 8), 12)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return True
                elif event.key == pygame.K_p:
                    tool = "pencil"
                elif event.key == pygame.K_e:
                    tool = "eraser"
                elif event.key == pygame.K_1:
                    tool = "square"
                elif event.key == pygame.K_2:
                    tool = "right_triangle"
                elif event.key == pygame.K_3:
                    tool = "equilateral"
                elif event.key == pygame.K_4:
                    tool = "rhombus"
                elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                    brush = min(30, brush + 1)
                elif event.key == pygame.K_MINUS:
                    brush = max(1, brush - 1)
                elif event.key == pygame.K_s:
                    pygame.image.save(canvas, "paint_canvas.png")
                elif event.key == pygame.K_c:
                    canvas.fill(WHITE)

            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = event.pos
                if pos[1] >= HEIGHT - 60:
                    idx = (pos[0] - 8) // 45
                    if 0 <= idx < len(palette) and pos[1] >= HEIGHT - 20:
                        color = palette[idx]
                    continue
                drawing = True
                start_pos = pos
                last_pos = pos

            if event.type == pygame.MOUSEBUTTONUP and drawing:
                end_pos = event.pos
                if tool == "square":
                    side = min(abs(end_pos[0] - start_pos[0]), abs(end_pos[1] - start_pos[1]))
                    rect = pygame.Rect(start_pos[0], start_pos[1], side, side)
                    if end_pos[0] < start_pos[0]:
                        rect.x -= side
                    if end_pos[1] < start_pos[1]:
                        rect.y -= side
                    pygame.draw.rect(canvas, color, rect, brush)
                elif tool == "right_triangle":
                    points = [start_pos, (end_pos[0], start_pos[1]), end_pos]
                    pygame.draw.polygon(canvas, color, points, brush)
                elif tool == "equilateral":
                    dx = end_pos[0] - start_pos[0]
                    dy = end_pos[1] - start_pos[1]
                    side = math.hypot(dx, dy)
                    height = side * math.sqrt(3) / 2
                    sign = 1 if dy >= 0 else -1
                    points = [start_pos, end_pos, (start_pos[0] + dx / 2 - sign * height * dy / max(side, 1), start_pos[1] + dy / 2 + sign * height * dx / max(side, 1))]
                    pygame.draw.polygon(canvas, color, points, brush)
                elif tool == "rhombus":
                    cx = (start_pos[0] + end_pos[0]) // 2
                    cy = (start_pos[1] + end_pos[1]) // 2
                    points = [(cx, start_pos[1]), (end_pos[0], cy), (cx, end_pos[1]), (start_pos[0], cy)]
                    pygame.draw.polygon(canvas, color, points, brush)
                drawing = False
                last_pos = None

            if event.type == pygame.MOUSEMOTION and drawing:
                if tool in ("pencil", "eraser"):
                    draw_color = WHITE if tool == "eraser" else color
                    pygame.draw.line(canvas, draw_color, last_pos, event.pos, brush)
                    pygame.draw.circle(canvas, draw_color, event.pos, max(1, brush // 2))
                    last_pos = event.pos

    return True


def wait_for_key():
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                waiting = False
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                waiting = False
        clock.tick(30)


# ---------------- MAIN MENU ----------------
running = True
while running:
    menu()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_1:
                running = racer()
            elif event.key == pygame.K_2:
                running = snake_game()
            elif event.key == pygame.K_3:
                running = paint()

pygame.quit()
