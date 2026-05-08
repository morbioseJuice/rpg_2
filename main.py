import pygame
import rooms as rooms

pygame.init()
pygame.font.init()

# screen
screen = pygame.display.set_mode((720, 480))
pygame.display.set_caption("movement test")

clock = pygame.time.Clock()

font = pygame.font.SysFont(None, 24)

current_room_name = "room2"
curroom = rooms.room_data[current_room_name]

# Shop text display
shop_text = ""

# Define rooms as a 2D grid (list of lists, where each sublist is a row)
rooms_grid = [
    ["blank", "blank", "blank", "room4", "room5"],
    ["blank", "nugg2", "nugg1", "hall1", "room6", "nugg3"], 
    ["room2", "room1", "corr1", "room3"],  # Row 0: room2 at (0,0), room1 at (1,0)
    ["blank", "blank", "shop1"]
]

# Generate room positions from the 2D grid
room_positions = {}
for y, row in enumerate(rooms_grid):
    for x, name in enumerate(row):
        room_positions[name] = (x, y)

def clear_screen():
    screen.fill((0, 0, 0))

def tile_type(tile):
    return tile[0] if isinstance(tile, list) else tile

def draw_screen():
    for y in range(ROOM_HEIGHT):
        screen_y = y * TILE_SIZE - camera_y
        if screen_y < -TILE_SIZE or screen_y >= SCREEN_HEIGHT:
            continue
        for x in range(ROOM_WIDTH):
            screen_x = x * TILE_SIZE - camera_x
            if screen_x < -TILE_SIZE or screen_x >= SCREEN_WIDTH:
                continue
            tile = curroom[y][x]
            t = tile_type(tile)

            if t == 7:
                # Smaller coin, centered
                pygame.draw.rect(screen, (255, 215, 0), (screen_x + 12, screen_y + 12, 24, 24))
            else:
                if t == 0:
                    color = (0, 0, 0) # empty
                elif t == 1:
                    color = (122, 122, 116) # wall
                elif t == 2:
                    color = (255, 0, 0) # death
                elif t == 3:
                    color = (0, 0, 255) # respawn point
                elif t == 4:
                    color = (0, 0, 0) # door opening
                elif t == 6:
                    color = (255, 255, 0) # nugget
                elif t == 9:
                    color = (122, 122, 116) # fake wall
                elif t == 10:
                    color = (139, 69, 19) # money bag
                elif t == 11:
                    color = (255, 0, 255) # orb
                elif t == 12:
                    color = (0, 0, 255) # water
                elif t == 13:
                    color = (255, 0, 0) # win flag
                elif t == 14:
                    color = (128, 128, 128) # locked door
                elif t == 15:
                    color = (255, 255, 0) # key
                elif t == 20:
                    color = (0, 128, 0) # wallet upgrade
                elif t == 23:
                    color = (128, 0, 128) # speed boots
                elif t == 24:
                    color = (0, 128, 128) # raft
                elif t == 25:
                    color = (255, 255, 0) # nugget purchase
                else:
                    color = (0, 0, 0) # default to empty

                pygame.draw.rect(screen, color, (screen_x, screen_y, TILE_SIZE, TILE_SIZE))

class Player:
    def __init__(self, x, y, speed=5):
        # position
        self.x = x
        self.y = y
        self.w = 30
        self.h = 30
        self.respawn_x = x
        self.respawn_y = y

        # movement
        self.speed = speed
        self.vx = 0
        self.vy = 0

        # stats
        self.deaths = 0
        self.nuggets = 0
        self.orbs = 0
        self.coin = 0
        self.items = [False, False, False]  # 0: coin capacity upgrade, 1: speed boots, 2: raft
        self.coinCapacity = 50
        self.doorkeys = 0
        self.oroom = rooms.room_data["room1"]  # default respawn room
        self.oroom_name = "room1"

    def set_respawn(self, x, y):
        self.respawn_x = x
        self.respawn_y = y
        self.oroom = curroom
        self.oroom_name = current_room_name

    def die(self):
        global current_room_name, curroom, ROOM_WIDTH, ROOM_HEIGHT
        self.x = self.respawn_x
        self.y = self.respawn_y
        current_room_name = self.oroom_name
        curroom = self.oroom
        ROOM_WIDTH = len(curroom[0])
        ROOM_HEIGHT = len(curroom)
        self.vx = 0
        self.vy = 0
        self.deaths += 1

    def draw_player(self):
        pygame.draw.rect(screen, (255, 255, 255), (self.x - camera_x, self.y - camera_y, self.w, self.h))

    def update(self):
        new_x = self.x + self.vx
        new_y = self.y + self.vy
        # check four corners for collision
        corners = [
            (new_x, new_y),
            (new_x + self.w - 1, new_y),
            (new_x, new_y + self.h - 1),
            (new_x + self.w - 1, new_y + self.h - 1)
        ]
        can_move = True
        for cx, cy in corners:
            tx = int(cx // TILE_SIZE)
            ty = int(cy // TILE_SIZE)
            if 0 <= tx < ROOM_WIDTH and 0 <= ty < ROOM_HEIGHT:
                t = tile_type(curroom[ty][tx])
                if t == 1 or (t == 12 and not self.items[2]):  # wall or water without raft
                    can_move = False
                    break
        if can_move:
            self.x = new_x
            self.y = new_y

    def check_respawn(self):
        checks = [
            (self.x, self.y),
            (self.x + self.w - 1, self.y),
            (self.x, self.y + self.h - 1),
            (self.x + self.w - 1, self.y + self.h - 1)
        ]
        for cx, cy in checks:
            tx = int(cx // TILE_SIZE)
            ty = int(cy // TILE_SIZE)
            if 0 <= tx < ROOM_WIDTH and 0 <= ty < ROOM_HEIGHT and tile_type(curroom[ty][tx]) == 3:
                self.set_respawn(tx * TILE_SIZE, ty * TILE_SIZE)
                break

    def check_death(self):
        checks = [
            (self.x, self.y),
            (self.x + self.w - 1, self.y),
            (self.x, self.y + self.h - 1),
            (self.x + self.w - 1, self.y + self.h - 1)
        ]
        for cx, cy in checks:
            tx = int(cx // TILE_SIZE)
            ty = int(cy // TILE_SIZE)
            if 0 <= tx < ROOM_WIDTH and 0 <= ty < ROOM_HEIGHT and tile_type(curroom[ty][tx]) == 2:
                self.die()
                break

    def check_collisions(self):
        global shop_text
        shop_text = ""
        for r in range(ROOM_HEIGHT):
            for c in range(ROOM_WIDTH):
                tile = curroom[r][c]
                t = tile_type(tile)
                px, py = self.x, self.y
                pw, ph = self.w, self.h
                tx, ty = c * TILE_SIZE, r * TILE_SIZE
                tw, th = TILE_SIZE, TILE_SIZE
                if px + pw > tx and px < tx + tw and py + ph > ty and py < ty + th:
                    if t == 3:  # respawn point
                        shop_text = "Respawn point set"
                    elif t == 6:  # nugget
                        curroom[r][c] = 0
                        self.nuggets += 1
                    elif t == 7:  # coin
                        if self.coin < self.coinCapacity:
                            curroom[r][c] = 0
                            self.coin += 1
                    elif t == 10:  # money bag
                        if self.coin < self.coinCapacity:
                            curroom[r][c] = 0
                            self.coin += 10
                    elif t == 11:  # orb
                        curroom[r][c] = 0
                        self.orbs += 1
                    elif t == 15:  # key
                        curroom[r][c] = 0
                        self.doorkeys += 1
                    elif t == 14:  # locked door
                        if self.doorkeys > 0:
                            self.doorkeys -= 1
                            curroom[r][c] = 0
                    elif t == 24:  # raft
                        curroom[r][c] = 0
                        self.items[2] = True
                    elif t == 20:  # pouch upgrade
                        shop_text = "Pouch Upgrade: Allows up to 200 coin storage.\nCost: 50 coins. Press space to buy."
                    elif t == 23:  # speed boots
                        shop_text = "Speed boots: Allow quick moving.\nCost: 100 coins. Press space to buy."
                    elif t == 25:  # nugget purchase
                        shop_text = "Nugget: They must have purpose...\nCost: 100 coins. Press space to buy."

    def check_shop_purchase(self):
        for r in range(ROOM_HEIGHT):
            for c in range(ROOM_WIDTH):
                tile = curroom[r][c]
                t = tile_type(tile)
                px, py = self.x, self.y
                pw, ph = self.w, self.h
                tx, ty = c * TILE_SIZE, r * TILE_SIZE
                tw, th = TILE_SIZE, TILE_SIZE
                if px + pw > tx and px < tx + tw and py + ph > ty and py < ty + th:
                    if t == 20:  # pouch upgrade
                        if self.coin >= 50 and not self.items[0]:
                            self.coin -= 50
                            self.items[0] = True
                            self.coinCapacity = 200
                            curroom[r][c] = 0
                            if r + 1 < ROOM_HEIGHT:
                                curroom[r+1][c] = 0
                    elif t == 23:  # speed boots
                        if self.coin >= 100 and not self.items[1]:
                            self.coin -= 100
                            self.items[1] = True
                            curroom[r][c] = 0
                            if r + 1 < ROOM_HEIGHT:
                                curroom[r+1][c] = 0
                    elif t == 25:  # nugget purchase
                        if self.coin >= 100:
                            self.coin -= 100
                            self.nuggets += 1
                            # Remove tiles as in JS
                            curroom[r][c] = 0
                            if r + 1 < ROOM_HEIGHT:
                                curroom[r+1][c] = 0

TILE_SIZE = 48
ROOM_WIDTH = len(curroom[0])
ROOM_HEIGHT = len(curroom)

SCREEN_WIDTH = 720  # TILE_SIZE * 15, since we scroll
SCREEN_HEIGHT = 480  # Fixed screen height for scrolling

camera_x = 0
camera_y = 0

spawn_x = (SCREEN_WIDTH - 48) // 2
spawn_y = (SCREEN_HEIGHT - 48) // 2
p1 = Player(spawn_x, spawn_y)

running = True
running = True
while running:
    # events (closing window, etc.)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # key input (this is the important part)
    keys = pygame.key.get_pressed()

    # Reset velocity
    p1.vx = 0
    p1.vy = 0

    if keys[pygame.K_a]:
        p1.vx = -p1.speed
    if keys[pygame.K_d]:
        p1.vx = p1.speed
    if keys[pygame.K_w]:
        p1.vy = -p1.speed
    if keys[pygame.K_s]:
        p1.vy = p1.speed

    if keys[pygame.K_o] and p1.items[1]:
        p1.vx *= 2
        p1.vy *= 2

    if keys[pygame.K_SPACE]:
        p1.check_shop_purchase()
    
    # draw

    clear_screen()
    draw_screen()
    p1.draw_player()

    # draw UI
    # Black panel at top
    pygame.draw.rect(screen, (0, 0, 0), (0, 0, SCREEN_WIDTH, 35))
    # Stats text
    screen.blit(font.render(f"Coins: {p1.coin}/{p1.coinCapacity}", True, (255, 215, 0)), (220, 10))
    screen.blit(font.render(f"Deaths: {p1.deaths}", True, (255, 255, 255)), (10, 10))
    screen.blit(font.render(f"Nuggets: {p1.nuggets}", True, (255, 255, 0)), (120, 10))
    screen.blit(font.render(f"Orbs: {p1.orbs}", True, (255, 0, 255)), (350, 10))
    screen.blit(font.render(f"Keys: {p1.doorkeys}", True, (255, 255, 0)), (450, 10))
    # screen.blit(font.render(f"Items: P:{'Y' if p1.items[0] else 'N'} B:{'Y' if p1.items[1] else 'N'} R:{'Y' if p1.items[2] else 'N'}", True, (255, 255, 255)), (10, 30))

    # Draw shop text if any
    if shop_text:
        lines = shop_text.split('\n')
        for i, line in enumerate(lines):
            screen.blit(font.render(line, True, (255, 255, 0)), (10, 60 + i * 25))

    # update

    p1.update()
    p1.check_respawn()
    p1.check_death()
    p1.check_collisions()

    # Check for room transitions at edges
    room_changed = False
    player_center_x = p1.x + p1.w / 2
    player_center_y = p1.y + p1.h / 2
    if player_center_x >= SCREEN_WIDTH:
        current_pos = room_positions[current_room_name]
        right_pos = (current_pos[0] + 1, current_pos[1])
        for name, pos in room_positions.items():
            if pos == right_pos:
                current_room_name = name
                curroom = rooms.room_data[current_room_name]
                p1.x = 0
                room_changed = True
                break
    elif player_center_x < 0:
        current_pos = room_positions[current_room_name]
        left_pos = (current_pos[0] - 1, current_pos[1])
        for name, pos in room_positions.items():
            if pos == left_pos:
                current_room_name = name
                curroom = rooms.room_data[current_room_name]
                p1.x = SCREEN_WIDTH - p1.w
                room_changed = True
                break
    if player_center_y >= SCREEN_HEIGHT:
        current_pos = room_positions[current_room_name]
        down_pos = (current_pos[0], current_pos[1] + 1)
        for name, pos in room_positions.items():
            if pos == down_pos:
                current_room_name = name
                curroom = rooms.room_data[current_room_name]
                p1.y = 0
                room_changed = True
                break
    elif player_center_y < 0:
        current_pos = room_positions[current_room_name]
        up_pos = (current_pos[0], current_pos[1] - 1)
        for name, pos in room_positions.items():
            if pos == up_pos:
                current_room_name = name
                curroom = rooms.room_data[current_room_name]
                p1.y = SCREEN_HEIGHT - p1.h
                room_changed = True
                break

    if room_changed:
        ROOM_WIDTH = len(curroom[0])
        ROOM_HEIGHT = len(curroom)
        print(f"Switched to room: {current_room_name}")

    # update camera
    camera_x = max(0, min((ROOM_WIDTH * TILE_SIZE - SCREEN_WIDTH), p1.x - SCREEN_WIDTH // 2))
    camera_y = max(0, min((ROOM_HEIGHT * TILE_SIZE - SCREEN_HEIGHT), p1.y - SCREEN_HEIGHT // 2))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()