import pygame
import math
from collections import deque
from datetime import datetime


# Draw all shapes
def draw_shape(surface, tool, color, start, end, size):
    x1, y1 = start
    x2, y2 = end

    if tool == "line":
        pygame.draw.line(surface, color, start, end, size)

    elif tool == "rectangle":
        rect = pygame.Rect(
            min(x1, x2),
            min(y1, y2),
            abs(x2 - x1),
            abs(y2 - y1)
        )
        pygame.draw.rect(surface, color, rect, size)

    elif tool == "circle":
        radius = int(math.hypot(x2 - x1, y2 - y1))
        pygame.draw.circle(surface, color, start, radius, size)

    elif tool == "square":
        side = max(abs(x2 - x1), abs(y2 - y1))

        square_x = x1 + side if x2 >= x1 else x1 - side
        square_y = y1 + side if y2 >= y1 else y1 - side

        rect = pygame.Rect(
            min(x1, square_x),
            min(y1, square_y),
            side,
            side
        )
        pygame.draw.rect(surface, color, rect, size)

    elif tool == "right_triangle":
        points = [start, (x2, y1), end]
        pygame.draw.polygon(surface, color, points, size)

    elif tool == "equilateral_triangle":
        left = min(x1, x2)
        right = max(x1, x2)
        top = min(y1, y2)
        bottom = max(y1, y2)

        box_width = right - left
        box_height = bottom - top

        side = min(box_width, (2 * box_height) / math.sqrt(3))

        if side > 0:
            triangle_height = side * math.sqrt(3) / 2
            center_x = (left + right) / 2
            top_y = top + (box_height - triangle_height) / 2

            points = [
                (round(center_x), round(top_y)),
                (round(center_x - side / 2), round(top_y + triangle_height)),
                (round(center_x + side / 2), round(top_y + triangle_height))
            ]

            pygame.draw.polygon(surface, color, points, size)

    elif tool == "rhombus":
        middle_x = (x1 + x2) // 2
        middle_y = (y1 + y2) // 2

        points = [
            (middle_x, min(y1, y2)),
            (max(x1, x2), middle_y),
            (middle_x, max(y1, y2)),
            (min(x1, x2), middle_y)
        ]

        pygame.draw.polygon(surface, color, points, size)


# Flood Fill
def flood_fill(surface, start_pos, new_color):
    width, height = surface.get_size()

    target_color = surface.get_at(start_pos)[:3]

    if target_color == new_color:
        return False

    queue = deque([start_pos])
    visited = {start_pos}

    while queue:
        x, y = queue.popleft()

        if surface.get_at((x, y))[:3] != target_color:
            continue

        surface.set_at((x, y), new_color)

        neighbors = [
            (x + 1, y),
            (x - 1, y),
            (x, y + 1),
            (x, y - 1)
        ]

        for nx, ny in neighbors:
            if 0 <= nx < width and 0 <= ny < height:
                if (nx, ny) not in visited:
                    if surface.get_at((nx, ny))[:3] == target_color:
                        visited.add((nx, ny))
                        queue.append((nx, ny))

    return True


# Save canvas
def save_canvas(surface):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    filename = f"my_drawing_{timestamp}.png"

    pygame.image.save(surface, filename)

    print(f"Drawing saved as {filename}")