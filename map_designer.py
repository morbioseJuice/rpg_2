import pygame
import sys

pygame.init()

# Colors for tiles (same as main.py)
def get_color(tile):
    if tile == 0:
        return (0, 0, 0)  # empty
    elif tile == 1:
        return (255, 255, 255)  # wall
    elif tile == 2:
        return (255, 0, 0)  # checkpoint
    elif isinstance(tile, list) and tile[0] == 9:
        return (0, 255, 0)  # checkpoint message
    else:
        return (128, 128, 128)  # other tiles, gray

# Default room size
ROOM_WIDTH = 15
ROOM_HEIGHT = 10
TILE_SIZE = 20

# Initialize room
room = [[0 for _ in range(ROOM_WIDTH)] for _ in range(ROOM_HEIGHT)]

# Screen
screen_width = ROOM_WIDTH * TILE_SIZE
screen_height = ROOM_HEIGHT * TILE_SIZE + 100  # extra for UI
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Map Designer")

clock = pygame.time.Clock()

current_tile = 0
font = pygame.font.SysFont(None, 24)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                current_tile += 1
            elif event.key == pygame.K_DOWN:
                current_tile = max(0, current_tile - 1)
            elif event.key == pygame.K_s:
                # Save to file
                with open('new_room.py', 'w') as f:
                    f.write('room = [\n')
                    for row in room:
                        f.write('    ' + str(row) + ',\n')
                    f.write(']\n')
                print("Room saved to new_room.py")
            elif event.key == pygame.K_l:
                # Load from file (simple, assume new_room.py exists)
                try:
                    with open('new_room.py', 'r') as f:
                        content = f.read()
                        # Simple parse, assume format
                        lines = content.split('\n')
                        room_lines = [line.strip() for line in lines if line.strip().startswith('[')]
                        room = []
                        for line in room_lines:
                            if line.endswith(','):
                                line = line[:-1]
                            row = eval(line)
                            room.append(row)
                        ROOM_HEIGHT = len(room)
                        ROOM_WIDTH = len(room[0]) if room else 0
                        screen_width = ROOM_WIDTH * TILE_SIZE
                        screen_height = ROOM_HEIGHT * TILE_SIZE + 100
                        screen = pygame.display.set_mode((screen_width, screen_height))
                    print("Room loaded from new_room.py")
                except:
                    print("Failed to load room")
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # left click
                mx, my = event.pos
                if my < ROOM_HEIGHT * TILE_SIZE:
                    tx = mx // TILE_SIZE
                    ty = my // TILE_SIZE
                    if 0 <= tx < ROOM_WIDTH and 0 <= ty < ROOM_HEIGHT:
                        room[ty][tx] = current_tile
        elif event.type == pygame.MOUSEMOTION:
            if event.buttons[0]:  # left button held during motion
                mx, my = event.pos
                if my < ROOM_HEIGHT * TILE_SIZE:
                    tx = mx // TILE_SIZE
                    ty = my // TILE_SIZE
                    if 0 <= tx < ROOM_WIDTH and 0 <= ty < ROOM_HEIGHT:
                        room[ty][tx] = current_tile

    # Draw
    screen.fill((50, 50, 50))

    # Draw grid
    for y in range(ROOM_HEIGHT):
        for x in range(ROOM_WIDTH):
            color = get_color(room[y][x])
            pygame.draw.rect(screen, color, (x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE))
            pygame.draw.rect(screen, (100, 100, 100), (x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE), 1)
            # Draw tile number
            tile_num = room[y][x]
            if isinstance(tile_num, list):
                text_str = str(tile_num[0])
            else:
                text_str = str(tile_num)
            text = font.render(text_str, True, (0, 0, 0))
            text_rect = text.get_rect(center=(x * TILE_SIZE + TILE_SIZE // 2, y * TILE_SIZE + TILE_SIZE // 2))
            screen.blit(text, text_rect)

    # UI
    ui_y = ROOM_HEIGHT * TILE_SIZE + 10
    text = font.render(f"Current tile: {current_tile} (Up/Down to change)", True, (255, 255, 255))
    screen.blit(text, (10, ui_y))
    text2 = font.render("Left click to set tile, S to save, L to load", True, (255, 255, 255))
    screen.blit(text2, (10, ui_y + 30))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()