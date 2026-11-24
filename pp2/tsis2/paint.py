import pygame
from tools import draw_shape, flood_fill, save_canvas
from collections import deque
from datetime import datetime

pygame.init()

# Window settings
WIDTH = 1000
HEIGHT = 700
TOOLBAR_WIDTH = 120
CANVAS_WIDTH = WIDTH - TOOLBAR_WIDTH

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("My Paint")

clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (190, 190, 190)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

# Color palette
colors = [
    (BLACK, pygame.Rect(10, 260, 30, 30)),
    (RED, pygame.Rect(65, 260, 30, 30)),
    (GREEN, pygame.Rect(10, 295, 30, 30)),
    (BLUE, pygame.Rect(65, 295, 30, 30)),
    (YELLOW, pygame.Rect(37, 330, 30, 30))
]

current_color = BLACK

# Tools
current_tool = "pencil"
brush_size = 5

tools = [
    ("pencil", "P - Pencil"),
    ("line", "L - Line"),
    ("rectangle", "R - Rect"),
    ("circle", "C - Circle"),
    ("eraser", "E - Eraser"),
    ("fill", "F - Fill"),
    ("text", "T - Text")
]

# Canvas
canvas = pygame.Surface((CANVAS_WIDTH, HEIGHT))
canvas.fill(WHITE)

# Drawing variables
drawing = False
start_pos = None
current_pos = None

# Text variables
text_active = False
text_position = None
text_content = ""
text_font = pygame.font.SysFont(None, 30)

# Undo / Redo history
history = [canvas.copy()]
history_index = 0


# Save history
def save_history():
    global history, history_index

    history = history[:history_index + 1]
    history.append(canvas.copy())
    history_index += 1

    if len(history) > 30:
        history.pop(0)
        history_index -= 1


# Undo
def undo():
    global history_index

    if history_index > 0:
        history_index -= 1
        canvas.blit(history[history_index], (0, 0))


# Redo
def redo():
    global history_index

    if history_index < len(history) - 1:
        history_index += 1
        canvas.blit(history[history_index], (0, 0))


# Confirm text and draw it permanently on the canvas
def finish_text():
    global text_active, text_position, text_content

    if text_active and text_position is not None and text_content:
        text_image = text_font.render(text_content, True, current_color)
        canvas.blit(text_image, text_position)
        save_history()

    text_active = False
    text_position = None
    text_content = ""


# Cancel text
def cancel_text():
    global text_active, text_position, text_content

    text_active = False
    text_position = None
    text_content = ""


# Fonts
font = pygame.font.SysFont(None, 22)
small_font = pygame.font.SysFont(None, 18)


# Main loop
running = True

while running:

    # Background
    screen.fill(GRAY)

    # Toolbar
    pygame.draw.rect(screen, GRAY, (0, 0, TOOLBAR_WIDTH, HEIGHT))

    # Title
    title = font.render("PAINT", True, BLACK)
    screen.blit(title, (38, 10))

    # Tools
    for i, (tool, label_text) in enumerate(tools):
        y = 45 + i * 25

        if current_tool == tool:
            pygame.draw.rect(
                screen,
                WHITE,
                (3, y - 3, TOOLBAR_WIDTH - 6, 23)
            )

        label = small_font.render(label_text, True, BLACK)
        screen.blit(label, (8, y))

    # Separator after tools
    pygame.draw.line(
        screen, BLACK, (5, 225), (TOOLBAR_WIDTH - 5, 225), 2
    )

    # Colors
    color_title = font.render("COLORS", True, BLACK)
    screen.blit(color_title, (25, 235))

    for color, rect in colors:
        pygame.draw.rect(screen, color, rect)

        if color == current_color:
            pygame.draw.rect(screen, WHITE, rect, 3)

    # Separator after colors
    pygame.draw.line(
        screen, BLACK, (5, 370), (TOOLBAR_WIDTH - 5, 370), 2
    )

    # Brush size
    size_title = font.render("SIZE", True, BLACK)
    screen.blit(size_title, (45, 380))

    sizes_text = [
        "1 - Small",
        "2 - Medium",
        "3 - Large"
    ]

    for i, label_text in enumerate(sizes_text):
        label = small_font.render(label_text, True, BLACK)
        screen.blit(label, (8, 405 + i * 23))

    # Separator after brush sizes
    pygame.draw.line(
        screen, BLACK, (5, 485), (TOOLBAR_WIDTH - 5, 485), 2
    )

    # Actions
    actions = [
        "X - Clear",
        "Ctrl+S - Save",
        "Ctrl+Z - Undo",
        "Ctrl+Y - Redo"
    ]

    for i, label_text in enumerate(actions):
        label = small_font.render(label_text, True, BLACK)
        screen.blit(label, (8, 495 + i * 27))

    # Create a temporary copy for previews
    preview = canvas.copy()

    # Shape preview while dragging
    if drawing and current_tool in ["line", "rectangle", "circle"]:
        draw_shape(
            preview,
            current_tool,
            current_color,
            start_pos,
            current_pos,
            brush_size
        )

    # Text preview while typing
    if text_active and text_position is not None:
        text_image = text_font.render(text_content, True, current_color)
        preview.blit(text_image, text_position)

        cursor_x = text_position[0] + text_font.size(text_content)[0]
        pygame.draw.line(
            preview,
            current_color,
            (cursor_x, text_position[1]),
            (cursor_x, text_position[1] + 25),
            1
        )

    # Show canvas
    screen.blit(preview, (TOOLBAR_WIDTH, 0))

    pygame.display.flip()

    # Events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Keyboard
        if event.type == pygame.KEYDOWN:

            # Keyboard handling while entering text
            if text_active:
                if event.key == pygame.K_RETURN:
                    finish_text()

                elif event.key == pygame.K_ESCAPE:
                    cancel_text()

                elif event.key == pygame.K_BACKSPACE:
                    text_content = text_content[:-1]

                elif (
                    event.key == pygame.K_s
                    and pygame.key.get_mods() & pygame.KMOD_CTRL
                ):
                    save_canvas(canvas)

                elif event.unicode and event.unicode.isprintable():
                    text_content += event.unicode

                continue

            # Tool selection
            if event.key == pygame.K_p:
                current_tool = "pencil"

            elif event.key == pygame.K_l:
                current_tool = "line"

            elif event.key == pygame.K_r:
                current_tool = "rectangle"

            elif event.key == pygame.K_c:
                current_tool = "circle"

            elif event.key == pygame.K_e:
                current_tool = "eraser"

            elif event.key == pygame.K_f:
                current_tool = "fill"

            elif event.key == pygame.K_t:
                current_tool = "text"

            # Brush size
            elif event.key == pygame.K_1:
                brush_size = 2

            elif event.key == pygame.K_2:
                brush_size = 5

            elif event.key == pygame.K_3:
                brush_size = 10

            # Clear canvas
            elif event.key == pygame.K_x:
                canvas.fill(WHITE)
                save_history()

            # Save canvas with Ctrl+S
            elif (
                event.key == pygame.K_s
                and pygame.key.get_mods() & pygame.KMOD_CTRL
            ):
                save_canvas(canvas)

            # Undo / Redo
            elif (
                event.key == pygame.K_z
                and pygame.key.get_mods() & pygame.KMOD_CTRL
            ):
                undo()

            elif (
                event.key == pygame.K_y
                and pygame.key.get_mods() & pygame.KMOD_CTRL
            ):
                redo()

        # Mouse button down
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_x, mouse_y = event.pos
            selected_color = False

            # Select color
            for color, rect in colors:
                if rect.collidepoint(event.pos):
                    current_color = color
                    selected_color = True
                    break

            # Start action on canvas
            if mouse_x >= TOOLBAR_WIDTH and not selected_color:
                canvas_x = mouse_x - TOOLBAR_WIDTH
                canvas_pos = (canvas_x, mouse_y)

                # Text tool
                if current_tool == "text":
                    text_active = True
                    text_position = canvas_pos
                    text_content = ""

                # Fill tool
                elif current_tool == "fill":
                    changed = flood_fill(canvas, canvas_pos, current_color)

                    if changed:
                        save_history()

                # Drawing tools
                else:
                    drawing = True
                    start_pos = canvas_pos
                    current_pos = canvas_pos

                    # Pencil initial point
                    if current_tool == "pencil":
                        pygame.draw.circle(
                            canvas,
                            current_color,
                            start_pos,
                            max(1, brush_size // 2)
                        )

                    # Eraser initial point
                    elif current_tool == "eraser":
                        pygame.draw.circle(
                            canvas,
                            WHITE,
                            start_pos,
                            max(1, brush_size // 2)
                        )

        # Mouse movement
        if event.type == pygame.MOUSEMOTION and drawing:
            mouse_x, mouse_y = event.pos

            current_pos = (
                max(0, min(mouse_x - TOOLBAR_WIDTH, CANVAS_WIDTH - 1)),
                max(0, min(mouse_y, HEIGHT - 1))
            )

            # Pencil
            if current_tool == "pencil":
                pygame.draw.line(
                    canvas,
                    current_color,
                    start_pos,
                    current_pos,
                    brush_size
                )
                start_pos = current_pos

            # Eraser
            elif current_tool == "eraser":
                pygame.draw.line(
                    canvas,
                    WHITE,
                    start_pos,
                    current_pos,
                    brush_size
                )
                start_pos = current_pos

        # Mouse button up
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and drawing:
            mouse_x, mouse_y = event.pos

            end_pos = (
                max(0, min(mouse_x - TOOLBAR_WIDTH, CANVAS_WIDTH - 1)),
                max(0, min(mouse_y, HEIGHT - 1))
            )

            # Finish shape
            if current_tool in ["line", "rectangle", "circle"]:
                draw_shape(
                    canvas,
                    current_tool,
                    current_color,
                    start_pos,
                    end_pos,
                    brush_size
                )

            drawing = False
            start_pos = None
            current_pos = None

            save_history()

    clock.tick(60)

pygame.quit()
