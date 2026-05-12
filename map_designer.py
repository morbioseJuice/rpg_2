import pygame
import sys

pygame.init()

# Colors for tiles (same as main.py)
def get_color(tile):
    t = tile if isinstance(tile, int) else tile[0]

    if t == 0:
        return (0, 0, 0)  # empty
    elif t == 1:
        return (122, 122, 116)  # wall
    elif t == 2:
        return (255, 0, 0)  # death
    elif t == 3:
        return (0, 0, 255)  # respawn point
    elif t == 4:
        return (0, 0, 0)  # door opening
    elif t == 6:
        return (255, 255, 0)  # nugget
    elif t == 7:
        return (255, 215, 0)  # coin
    elif t == 9:
        return (122, 122, 116)  # fake wall
    elif t == 10:
        return (139, 69, 19)  # money bag
    elif t == 11:
        return (255, 0, 255)  # orb
    elif t == 12:
        return (0, 0, 255)  # water
    elif t == 13:
        return (255, 0, 0)  # win flag
    elif t == 14:
        return (210, 210, 210)  # locked door
    elif t == 15:
        return (255, 255, 0)  # key
    elif t == 20:
        return (0, 128, 0)  # wallet upgrade
    elif t == 23:
        return (128, 0, 128)  # speed boots
    elif t == 24:
        return (0, 128, 128)  # raft
    elif t == 25:
        return (255, 255, 0)  # nugget purchase
    elif t == 26:
        return (200, 180, 140)  # sign
    elif t == 30:
        return (40, 200, 60)  # slime spawn
    else:
        return (128, 128, 128)  # unknown, gray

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
            tile_num = room[y][x]
            t = tile_num if isinstance(tile_num, int) else tile_num[0]
            sx = x * TILE_SIZE
            sy = y * TILE_SIZE

            if t == 7:
                # Coin
                pygame.draw.rect(screen, get_color(0), (sx, sy, TILE_SIZE, TILE_SIZE))
                pygame.draw.circle(screen, (255, 215, 0), (sx + TILE_SIZE // 2, sy + TILE_SIZE // 2), 3)
            elif t == 14:
                # Locked door with keyhole
                pygame.draw.rect(screen, get_color(t), (sx, sy, TILE_SIZE, TILE_SIZE))
                pygame.draw.circle(screen, (0, 0, 0), (sx + TILE_SIZE // 2, sy + TILE_SIZE // 2 - 2), 2)
                pygame.draw.rect(screen, (0, 0, 0), (sx + TILE_SIZE // 2 - 1, sy + TILE_SIZE // 2 + 1, 2, 3))
            elif t == 15:
                # Key
                pygame.draw.rect(screen, get_color(0), (sx, sy, TILE_SIZE, TILE_SIZE))
                key_color = (255, 255, 0)
                pygame.draw.circle(screen, key_color, (sx + 3, sy + TILE_SIZE // 2), 2)
                pygame.draw.rect(screen, key_color, (sx + 4, sy + TILE_SIZE // 2 - 1, 7, 2))
                pygame.draw.rect(screen, key_color, (sx + 11, sy + TILE_SIZE // 2 + 1, 1, 2))
                pygame.draw.rect(screen, key_color, (sx + 13, sy + TILE_SIZE // 2 + 1, 1, 2))
            elif t == 26:
                # Sign: board on top, post below
                pygame.draw.rect(screen, get_color(t), (sx + 2, sy + 1, 16, 8))
                pygame.draw.rect(screen, (100, 80, 40), (sx + 2, sy + 1, 16, 8), 1)
                pygame.draw.rect(screen, (139, 90, 43), (sx + 7, sy + 9, 6, 10))
            elif t == 3:
                # Checkpoint flag
                pygame.draw.rect(screen, (0, 0, 0), (sx, sy, TILE_SIZE, TILE_SIZE))
                pygame.draw.rect(screen, (100, 100, 100), (sx + 9, sy + 6, 2, 14))
                pygame.draw.polygon(screen, (0, 0, 255), [(sx + 11, sy + 6), (sx + 19, sy + 6), (sx + 19, sy + 12), (sx + 11, sy + 10)])
            elif t == 30:
                # Slime spawn
                pygame.draw.rect(screen, (0, 0, 0), (sx, sy, TILE_SIZE, TILE_SIZE))
                is_key = isinstance(tile, list) and len(tile) > 1 and tile[1]
                slime_color = (255, 255, 100) if is_key else (40, 200, 60)
                pygame.draw.ellipse(screen, slime_color, (sx + 3, sy + 7, 14, 10))
                if is_key:
                    pygame.draw.circle(screen, (255, 255, 0), (sx + 10, sy + 12), 2)
            else:
                color = get_color(tile_num)
                pygame.draw.rect(screen, color, (sx, sy, TILE_SIZE, TILE_SIZE))

            pygame.draw.rect(screen, (100, 100, 100), (sx, sy, TILE_SIZE, TILE_SIZE), 1)

            # Draw tile number (skip 0)
            if t != 0:
                if isinstance(tile_num, list):
                    text_str = str(tile_num[0])
                else:
                    text_str = str(tile_num)
                text = font.render(text_str, True, (255, 255, 255))
                text_rect = text.get_rect(center=(sx + TILE_SIZE // 2, sy + TILE_SIZE // 2))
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