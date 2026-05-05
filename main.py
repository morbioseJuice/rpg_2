import pygame
import rooms as rooms

pygame.init()

# screen
screen = pygame.display.set_mode((720, 480))
pygame.display.set_caption("movement test")

clock = pygame.time.Clock()

current_room_name = "room2"
curroom = rooms.room_data[current_room_name]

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
            if t == 0:
                color = (0, 0, 0) # empty
            elif t == 1:
                color = (122, 122, 116) # wall
            elif t == 2:
                color = (255, 0, 0) # death
            elif t == 3:
                color = (0, 0, 255) # respawn point
            elif t == 4:
                color = (255, 255, 0) # door
            elif isinstance(tile, list) and tile[0] == 9:
                color = (0, 255, 0) # checkpoint message
            else:
                color = (0, 0, 0) # default to empty

            pygame.draw.rect(screen, color, (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
def find_doors():
    doors = {}
    for room_name, room in rooms.room_data.items():
        for y, row in enumerate(room):
            for x, tile in enumerate(row):
                if tile_type(tile) == 4 and isinstance(tile, list) and len(tile) > 1:
                    door_id = tile[1]
                    doors.setdefault(door_id, []).append((room_name, x, y))
    return doors

def get_door_destination(room_name, tx, ty):
    tile = curroom[ty][tx]
    if tile_type(tile) != 4 or not isinstance(tile, list) or len(tile) < 2:
        return None
    door_id = tile[1]
    candidates = door_map.get(door_id, [])
    for dest_room, dx, dy in candidates:
        if dest_room != room_name or dx != tx or dy != ty:
            return dest_room, dx * TILE_SIZE, dy * TILE_SIZE
    return None

def switch_room(dest_room_name):
    global current_room_name, curroom, ROOM_WIDTH, ROOM_HEIGHT, camera_x, camera_y
    current_room_name = dest_room_name
    curroom = rooms.room_data[current_room_name]
    ROOM_WIDTH = len(curroom[0])
    ROOM_HEIGHT = len(curroom)
    camera_x = max(0, min((ROOM_WIDTH * TILE_SIZE - SCREEN_WIDTH), p1.x - SCREEN_WIDTH // 2))
    camera_y = max(0, min((ROOM_HEIGHT * TILE_SIZE - SCREEN_HEIGHT), p1.y - SCREEN_HEIGHT // 2))

door_map = find_doors()

def handle_door(player):
    if player.door_cooldown > 0:
        return
    checks = [
        (player.x, player.y),
        (player.x + player.w - 1, player.y),
        (player.x, player.y + player.h - 1),
        (player.x + player.w - 1, player.y + player.h - 1)
    ]
    for cx, cy in checks:
        tx = int(cx // TILE_SIZE)
        ty = int(cy // TILE_SIZE)
        if 0 <= tx < ROOM_WIDTH and 0 <= ty < ROOM_HEIGHT and tile_type(curroom[ty][tx]) == 4:
            dest = get_door_destination(current_room_name, tx, ty)
            if dest:
                dest_room, new_x, new_y = dest
                player.x = new_x
                player.y = new_y
                player.vx = 0
                player.vy = 0
                player.door_cooldown = 10
                switch_room(dest_room)
            break
class Player:
    def __init__(self, x, y, speed=5):
        # position
        self.x = x
        self.y = y
        self.w = 48
        self.h = 48
        self.respawn_x = x
        self.respawn_y = y
        self.door_cooldown = 0

        # movement
        self.speed = speed
        self.vx = 0
        self.vy = 0

    def set_respawn(self, x, y):
        self.respawn_x = x
        self.respawn_y = y

    def die(self):
        self.x = self.respawn_x
        self.y = self.respawn_y
        self.vx = 0
        self.vy = 0
        self.door_cooldown = 0

    def draw_player(self):
        pygame.draw.rect(screen, (255, 255, 255), (self.x - camera_x, self.y - camera_y, self.w, self.h))

    def update(self):
        if self.door_cooldown > 0:
            self.door_cooldown -= 1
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
            if not (0 <= tx < ROOM_WIDTH and 0 <= ty < ROOM_HEIGHT) or tile_type(curroom[ty][tx]) == 1:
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
    
    # draw

    clear_screen()
    draw_screen()
    p1.draw_player()

    # update

    p1.update()
    handle_door(p1)
    p1.check_respawn()
    p1.check_death()

    # update camera
    camera_x = max(0, min((ROOM_WIDTH * TILE_SIZE - SCREEN_WIDTH), p1.x - SCREEN_WIDTH // 2))
    camera_y = max(0, min((ROOM_HEIGHT * TILE_SIZE - SCREEN_HEIGHT), p1.y - SCREEN_HEIGHT // 2))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()