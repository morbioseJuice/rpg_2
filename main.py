import pygame
import math
import random
import rooms as rooms

pygame.init()
pygame.font.init()

# screen
SCREEN_WIDTH = 720  # TILE_SIZE * 15, since we scroll
SCREEN_HEIGHT = 480  # Fixed screen height for scrolling
fullscreen = False
display_surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
fullscreen_text_queue = []
present_scale = 1.0
present_offset_x = 0
present_offset_y = 0
pygame.display.set_caption("movement test")

clock = pygame.time.Clock()

font = pygame.font.SysFont(None, 24)


def render_text(text, color, pos, text_font=None):
    text_font = text_font or font
    rendered = text_font.render(text, True, color)
    if fullscreen:
        fullscreen_text_queue.append((text, color, pos, text_font.get_height()))
    else:
        screen.blit(rendered, pos)
    return rendered


def set_fullscreen(enabled):
    global fullscreen, display_surface
    fullscreen = enabled
    if fullscreen:
        display_surface = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    else:
        display_surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("movement test")


def present_screen():
    global present_scale, present_offset_x, present_offset_y
    display_w, display_h = display_surface.get_size()
    scale = min(display_w / SCREEN_WIDTH, display_h / SCREEN_HEIGHT)
    if fullscreen:
        scale = max(1, int(scale))
    present_scale = scale
    scaled_w = max(1, int(SCREEN_WIDTH * scale))
    scaled_h = max(1, int(SCREEN_HEIGHT * scale))
    offset_x = (display_w - scaled_w) // 2
    offset_y = (display_h - scaled_h) // 2
    present_offset_x = offset_x
    present_offset_y = offset_y

    display_surface.fill((0, 0, 0))
    if scaled_w == SCREEN_WIDTH and scaled_h == SCREEN_HEIGHT:
        display_surface.blit(screen, (offset_x, offset_y))
    else:
        scaled_screen = pygame.transform.scale(screen, (scaled_w, scaled_h))
        display_surface.blit(scaled_screen, (offset_x, offset_y))

    if fullscreen:
        for text, color, pos, font_height in fullscreen_text_queue:
            scaled_font = pygame.font.SysFont(None, max(1, int(font_height * scale)))
            rendered = scaled_font.render(text, True, color)
            text_x = offset_x + int(pos[0] * scale)
            text_y = offset_y + int(pos[1] * scale)
            display_surface.blit(rendered, (text_x, text_y))
        fullscreen_text_queue.clear()
    pygame.display.flip()

current_room_name = "room2"
curroom = rooms.room_data[current_room_name]

# Shop text display
shop_text = ""
in_shop_range = False
# Sign text display
sign_text = ""
# Loot notification
loot_text = ""
loot_timer = 0
# Command panel
command_panel_active = False
command_text = ""
command_message = ""
command_message_timer = 0
command_lines = []
cheats_enabled = False
# End credits
credits_active = False
credits_scroll_y = 0
credits_scroll_speed = 0.45
credits_fade_active = False
credits_fade_alpha = 0
credits_fade_speed = 2
# Sword shop menu
sword_menu_active = False
sword_menu_open = False
sword_menu_selected = 0
sword_menu_message = ""
sword_menu_message_timer = 0

# Sword upgrade data: [name, cost, description]
SWORD_UPGRADES = [
    ["Damage", 50, "+40% damage per level"],
    ["Attack Radius", 40, "+4% attack radius per level"],
    ["Attack Cooldown", 60, "Attack 3% faster per level"],
    ["Enemy Coins", 75, "+1 coin from enemies per level"],
]
SWORD_UPGRADE_MAX_LEVELS = [5, 5, 5, 5]

# Define rooms as a 2D grid (list of lists, where each sublist is a row)
rooms_grid = [
    ["blank", "blank", "blank", "blank", "room4", "room5"],
    ["blank", "nugg2", "nugg1", "blank", "hall1", "room6", "nugg3"],
    ["room2", "room1", "corr1", "enem1", "room3", "corr2", "boss"],  # Row 0: room2 at (0,0), room1 at (1,0)
    ["blank", "blank", "shop1", "blank", "blank", "hall2"],
    ["blank", "blank", "blank", "blank", "blank", "room7"],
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


def count_tile_in_rooms(tile_id):
    total = 0
    for room in rooms.room_data.values():
        for row in room:
            total += sum(1 for tile in row if tile_type(tile) == tile_id)
    return total


TOTAL_NUGGETS = count_tile_in_rooms(6)
TOTAL_ROOMS = len({name for row in rooms_grid for name in row if name != "blank"})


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
                # Coin
                pygame.draw.rect(screen, (0, 0, 0), (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
                pygame.draw.rect(screen, (255, 215, 0), (screen_x + 12, screen_y + 12, 24, 24))
            elif t == 10:
                # Money bag
                pygame.draw.rect(screen, (0, 0, 0), (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
                pygame.draw.rect(screen, (139, 69, 19), (screen_x + 8, screen_y + 12, 32, 28))
                pygame.draw.rect(screen, (101, 50, 15), (screen_x + 10, screen_y + 8, 28, 4))
                pygame.draw.circle(screen, (101, 50, 15), (screen_x + 24, screen_y + 8), 2)
            elif t == 14:
                # Locked door with keyhole
                pygame.draw.rect(screen, (210, 210, 210), (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
                pygame.draw.circle(screen, (0, 0, 0), (screen_x + 24, screen_y + 22), 6)
                pygame.draw.rect(screen, (0, 0, 0), (screen_x + 22, screen_y + 28, 4, 8))
            elif t == 15:
                # Key: head circle + shaft + teeth
                key_color = (255, 255, 0)
                pygame.draw.circle(screen, key_color, (screen_x + 12, screen_y + 24), 9)
                pygame.draw.rect(screen, key_color, (screen_x + 18, screen_y + 22, 22, 5))
                pygame.draw.rect(screen, key_color, (screen_x + 36, screen_y + 27, 4, 5))
                pygame.draw.rect(screen, key_color, (screen_x + 42, screen_y + 27, 4, 5))
            elif t == 26:
                # Sign: board on top, post below
                pygame.draw.rect(screen, (200, 180, 140), (screen_x + 8, screen_y + 4, 32, 20))
                pygame.draw.rect(screen, (100, 80, 40), (screen_x + 8, screen_y + 4, 32, 20), 2)
                pygame.draw.rect(screen, (139, 90, 43), (screen_x + 20, screen_y + 24, 8, 20))
            elif t == 27:
                # Sword upgrade anvil
                pygame.draw.rect(screen, (35, 35, 45), (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
                pygame.draw.rect(screen, (120, 120, 135), (screen_x + 8, screen_y + 24, 32, 10))
                pygame.draw.rect(screen, (90, 90, 105), (screen_x + 16, screen_y + 34, 16, 8))
                pygame.draw.line(screen, (220, 220, 230), (screen_x + 14, screen_y + 12), (screen_x + 34, screen_y + 32), 4)
                pygame.draw.line(screen, (150, 90, 45), (screen_x + 10, screen_y + 32), (screen_x + 20, screen_y + 22), 4)
            elif t == 3:
                # Checkpoint flag
                pygame.draw.rect(screen, (0, 0, 0), (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
                pygame.draw.rect(screen, (100, 100, 100), (screen_x + 22, screen_y + 12, 4, 28))
                pygame.draw.polygon(screen, (0, 0, 255), [(screen_x + 26, screen_y + 12), (screen_x + 42, screen_y + 12), (screen_x + 42, screen_y + 24), (screen_x + 26, screen_y + 20)])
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
                elif t == 20:
                    color = (0, 128, 0) # wallet upgrade
                elif t == 23:
                    color = (128, 0, 128) # speed boots
                elif t == 24:
                    color = (0, 128, 128) # raft
                elif t == 25:
                    color = (0, 128, 128) # raft purchase
                elif t == 30:
                    color = (0, 0, 0) # slime spawn marker (invisible)
                elif t == 31:
                    color = (0, 0, 0) # boss slime spawn marker (invisible)
                else:
                    color = (0, 0, 0) # default to empty

                pygame.draw.rect(screen, color, (screen_x, screen_y, TILE_SIZE, TILE_SIZE))

def draw_sword_menu(player):
    if not sword_menu_open:
        return

    panel_w = 430
    panel_h = 295
    panel_x = (SCREEN_WIDTH - panel_w) // 2
    panel_y = (SCREEN_HEIGHT - panel_h) // 2
    pygame.draw.rect(screen, (18, 18, 24), (panel_x, panel_y, panel_w, panel_h))
    pygame.draw.rect(screen, (220, 220, 230), (panel_x, panel_y, panel_w, panel_h), 2)

    title = font.render("Sword Upgrades", True, (255, 255, 255))
    render_text("Sword Upgrades", (255, 255, 255), (panel_x + 18, panel_y + 15))
    coins = font.render(f"Coins: {player.coin}/{player.coinCapacity}", True, (255, 215, 0))
    render_text(f"Coins: {player.coin}/{player.coinCapacity}", (255, 215, 0), (panel_x + panel_w - coins.get_width() - 18, panel_y + 15))

    levels = player.get_sword_upgrade_levels()
    for i, (name, cost, description) in enumerate(SWORD_UPGRADES):
        row_y = panel_y + 55 + i * 48
        selected = i == sword_menu_selected
        row_color = (55, 55, 70) if selected else (30, 30, 40)
        pygame.draw.rect(screen, row_color, (panel_x + 14, row_y, panel_w - 28, 40))
        if selected:
            pygame.draw.rect(screen, (255, 255, 180), (panel_x + 14, row_y, panel_w - 28, 40), 2)
        marker = ">" if selected else " "
        max_level = SWORD_UPGRADE_MAX_LEVELS[i]
        cost_text = "MAX" if levels[i] >= max_level else f"Cost {cost}"
        line = f"{marker} {name}  Lv {levels[i]}/{max_level}  {cost_text}"
        render_text(line, (255, 255, 255), (panel_x + 24, row_y + 5))
        render_text(description, (190, 190, 200), (panel_x + 42, row_y + 22))

    help_text = "W/S or arrows: choose    J/Enter: buy    Esc/K: close"
    render_text(help_text, (180, 220, 255), (panel_x + 18, panel_y + panel_h - 35))
    if sword_menu_message_timer > 0:
        color = (120, 255, 140) if "Upgraded" in sword_menu_message else (255, 120, 120)
        msg = font.render(sword_menu_message, True, color)
        render_text(sword_menu_message, color, (panel_x + panel_w - msg.get_width() - 18, panel_y + panel_h - 65))


def parse_command_int(parts, index, minimum=0, maximum=None):
    if len(parts) <= index:
        return None
    try:
        value = int(parts[index])
    except ValueError:
        return None
    if maximum is not None:
        value = min(value, maximum)
    return max(minimum, value)


def force_player_respawn(player):
    global current_room_name, curroom, ROOM_WIDTH, ROOM_HEIGHT, enemies
    player.x = player.respawn_x
    player.y = player.respawn_y
    current_room_name = player.oroom_name
    curroom = player.oroom
    ROOM_WIDTH = len(curroom[0])
    ROOM_HEIGHT = len(curroom)
    player.vx = 0
    player.vy = 0
    player.rooms_found.add(current_room_name)
    enemies = spawn_slimes_for_room(curroom)


def player_can_stand_at(player, x, y):
    corners = [
        (x, y),
        (x + player.w - 1, y),
        (x, y + player.h - 1),
        (x + player.w - 1, y + player.h - 1)
    ]
    for cx, cy in corners:
        tx = int(cx // TILE_SIZE)
        ty = int(cy // TILE_SIZE)
        if not (0 <= tx < ROOM_WIDTH and 0 <= ty < ROOM_HEIGHT):
            return False
        if tile_type(curroom[ty][tx]) in (1, 2, 12, 14):
            return False
    return True


def move_player_to_nearest_open_spot(player):
    center_tx = int((player.x + player.w / 2) // TILE_SIZE)
    center_ty = int((player.y + player.h / 2) // TILE_SIZE)
    max_radius = max(ROOM_WIDTH, ROOM_HEIGHT)
    for radius in range(max_radius + 1):
        candidates = []
        for ty in range(center_ty - radius, center_ty + radius + 1):
            for tx in range(center_tx - radius, center_tx + radius + 1):
                if max(abs(tx - center_tx), abs(ty - center_ty)) == radius:
                    candidates.append((tx, ty))
        candidates.sort(key=lambda pos: (pos[0] - center_tx) ** 2 + (pos[1] - center_ty) ** 2)
        for tx, ty in candidates:
            x = tx * TILE_SIZE + (TILE_SIZE - player.w) // 2
            y = ty * TILE_SIZE + (TILE_SIZE - player.h) // 2
            if player_can_stand_at(player, x, y):
                player.x = x
                player.y = y
                player.vx = 0
                player.vy = 0
                return True
    return False


def get_room_grid_position(room_name):
    return room_positions.get(room_name, (0, 0))


def get_global_tile_position(room_name, tile_x, tile_y):
    room_x, room_y = get_room_grid_position(room_name)
    return room_x * ROOM_WIDTH + tile_x, room_y * ROOM_HEIGHT + tile_y


def direction_to_target(player, room_name, tile_x, tile_y):
    player_tile_x = int((player.x + player.w / 2) // TILE_SIZE)
    player_tile_y = int((player.y + player.h / 2) // TILE_SIZE)
    current_room_x, current_room_y = get_room_grid_position(current_room_name)
    target_room_x, target_room_y = get_room_grid_position(room_name)
    room_dx = target_room_x - current_room_x
    room_dy = target_room_y - current_room_y

    if room_dx != 0 or room_dy != 0:
        if abs(room_dx) >= abs(room_dy):
            return "right" if room_dx > 0 else "left"
        return "down" if room_dy > 0 else "up"

    dx = tile_x - player_tile_x
    dy = tile_y - player_tile_y
    if dx == 0 and dy == 0:
        return "right here"

    if abs(dx) >= abs(dy):
        return "right" if dx > 0 else "left"
    return "down" if dy > 0 else "up"


def find_nearest_tile(player, tile_ids):
    player_tile_x = int((player.x + player.w / 2) // TILE_SIZE)
    player_tile_y = int((player.y + player.h / 2) // TILE_SIZE)
    player_global_x, player_global_y = get_global_tile_position(current_room_name, player_tile_x, player_tile_y)
    nearest = None
    nearest_dist = None
    for room_name, room in rooms.room_data.items():
        if room_name == "blank":
            continue
        for y, row in enumerate(room):
            for x, tile in enumerate(row):
                if tile_type(tile) in tile_ids:
                    global_x, global_y = get_global_tile_position(room_name, x, y)
                    dist = abs(global_x - player_global_x) + abs(global_y - player_global_y)
                    if nearest is None or dist < nearest_dist:
                        nearest = (room_name, x, y)
                        nearest_dist = dist
    return nearest


def reveal_current_room_secrets():
    revealed = 0
    for y, row in enumerate(curroom):
        for x, tile in enumerate(row):
            if tile_type(tile) == 9:
                curroom[y][x] = 0
                revealed += 1
    return revealed


def run_find_command(parts, player):
    if len(parts) < 2:
        return "Use /find [nugget/boss/enemy/secret]"
    target = parts[1]
    if target == "secret":
        revealed = reveal_current_room_secrets()
        if revealed == 1:
            return "Revealed 1 secret wall"
        return f"Revealed {revealed} secret walls"

    target_tiles = {
        "nugget": {6},
        "boss": {31},
        "enemy": {30, 31},
    }
    if target not in target_tiles:
        return "Use /find [nugget/boss/enemy/secret]"

    nearest = find_nearest_tile(player, target_tiles[target])
    if nearest is None:
        return f"No {target} found"
    room_name, tile_x, tile_y = nearest
    direction = direction_to_target(player, room_name, tile_x, tile_y)
    if room_name == current_room_name:
        return f"Nearest {target}: {direction}"
    return f"Nearest {target}: {direction} ({room_name})"


def run_command(command, player):
    global command_message, command_message_timer, command_lines, cheats_enabled
    cleaned = command.strip().lower()
    parts = cleaned.split()
    command_lines = []
    if not parts:
        command_message = "Unknown command"
    elif parts[0] == "/commands":
        command_message = "Commands"
        command_lines = [
            "/commands",
            "/cheats",
            "/stuck",
        ]
        if cheats_enabled:
            command_lines += [
                "/find [nugget/boss/enemy/secret]",
                "/invulnerable",
                "/noclip",
                "/coin [add/set] [int]",
                "/wallet [int]",
                "/key [add/set] [int]",
                "/respawn",
                "/nugget [int]",
                "/maxstats",
                "/sword [ability] [int]",
                "/boss health [int]",
                "/tp [roomname]",
            ]
    elif parts[0] == "/cheats":
        cheats_enabled = True
        command_message = "Cheats enabled"
    elif parts[0] == "/stuck":
        if move_player_to_nearest_open_spot(player):
            command_message = "Moved to open spot"
        else:
            command_message = "No open spot found"
    elif not cheats_enabled:
        command_message = "Use /cheats first"
    elif parts[0] == "/find":
        command_message = run_find_command(parts, player)
    elif parts[0] == "/invulnerable":
        player.invulnerable = not player.invulnerable
        state = "on" if player.invulnerable else "off"
        command_message = f"Invulnerable {state}"
    elif parts[0] == "/noclip":
        player.noclip = not player.noclip
        state = "on" if player.noclip else "off"
        command_message = f"Noclip {state}"
    elif parts[0] == "/coin":
        value = parse_command_int(parts, 2)
        if len(parts) < 3 or parts[1] not in ("add", "set") or value is None:
            command_message = "Use /coin [add/set] [int]"
        else:
            if parts[1] == "add":
                player.coinCapacity = max(player.coinCapacity, player.coin + value)
                player.coin += value
                player.coins_collected += value
                command_message = f"Added {value} coins"
            else:
                player.coinCapacity = max(player.coinCapacity, value)
                player.coin = value
                command_message = f"Coins set to {value}"
    elif parts[0] == "/wallet":
        value = parse_command_int(parts, 1, 1)
        if value is None:
            command_message = "Use /wallet [int]"
        else:
            player.coinCapacity = value
            player.coin = min(player.coin, player.coinCapacity)
            command_message = f"Wallet set to {value}"
    elif parts[0] == "/key":
        if len(parts) == 1:
            player.doorkeys += 1
            command_message = "Added 1 key"
        else:
            value = parse_command_int(parts, 2)
            if len(parts) < 3 or parts[1] not in ("add", "set") or value is None:
                command_message = "Use /key [add/set] [int]"
            elif parts[1] == "add":
                player.doorkeys += value
                command_message = f"Added {value} keys"
            else:
                player.doorkeys = value
                command_message = f"Keys set to {value}"
    elif parts[0] == "/respawn":
        force_player_respawn(player)
        command_message = "Respawned"
    elif parts[0] == "/tp":
        if len(parts) < 2:
            command_message = "Use /tp [roomname]"
        elif parts[1] not in rooms.room_data:
            command_message = f"Unknown room: {parts[1]}"
        else:
            teleport_player_to_room(player, parts[1])
            command_message = f"Teleported to {parts[1]}"
    elif parts[0] == "/nugget":
        value = parse_command_int(parts, 1, 0, TOTAL_NUGGETS)
        if value is None:
            command_message = "Use /nugget [int]"
        else:
            player.nuggets = value
            command_message = f"Nuggets set to {value}"
    elif parts[0] == "/maxstats":
        player.max_debug_items()
        command_message = "Stats maxed"
    elif parts[0] == "/boss":
        value = parse_command_int(parts, 2, 1)
        if len(parts) < 3 or parts[1] != "health" or value is None:
            command_message = "Use /boss health [int]"
        elif set_current_boss_health(value):
            command_message = f"Boss health set to {value}"
        else:
            command_message = "No boss here"
    elif parts[0] == "/sword":
        sword_names = {
            "damage": "damage_level",
            "radius": "range_level",
            "range": "range_level",
            "cooldown": "cooldown_level",
            "speed": "cooldown_level",
            "coins": "coin_level",
            "coin": "coin_level",
            "enemycoins": "coin_level",
        }
        if len(parts) < 3 or parts[1] not in sword_names:
            command_message = "Use /sword [ability (damage|range|speed|coin)] [int]"
        else:
            value = parse_command_int(parts, 2, 0, max(SWORD_UPGRADE_MAX_LEVELS))
            if value is None:
                command_message = "Use /sword [ability (damage|range|speed|coin)] [int]"
            else:
                attr = sword_names[parts[1]]
                max_level = SWORD_UPGRADE_MAX_LEVELS[["damage_level", "range_level", "cooldown_level", "coin_level"].index(attr)]
                setattr(player, attr, min(value, max_level))
                command_message = f"{parts[1]} set to {min(value, max_level)}"
    else:
        command_message = "Unknown command"
    command_message_timer = 300 if command_lines else 120


def draw_command_panel():
    if not command_panel_active and command_message_timer <= 0:
        return

    panel_w = 330
    panel_h = 58 + len(command_lines) * 22
    panel_x = SCREEN_WIDTH - panel_w - 10
    panel_y = 45
    pygame.draw.rect(screen, (8, 8, 12), (panel_x, panel_y, panel_w, panel_h))
    pygame.draw.rect(screen, (180, 180, 190), (panel_x, panel_y, panel_w, panel_h), 2)

    if command_panel_active:
        label = font.render(command_text + "_", True, (255, 255, 255))
        label_text = command_text + "_"
        label_color = (255, 255, 255)
    else:
        label = font.render(command_message, True, (140, 255, 160))
        label_text = command_message
        label_color = (140, 255, 160)
    render_text(label_text, label_color, (panel_x + 12, panel_y + 19))

    if not command_panel_active:
        for i, line in enumerate(command_lines):
            render_text(line, (220, 220, 230), (panel_x + 12, panel_y + 45 + i * 22))


def draw_boss_bar(enemies):
    boss = None
    for enemy in enemies:
        if isinstance(enemy, BossSlime) and enemy.alive:
            boss = enemy
            break
    if boss is None:
        return

    bar_w = 420
    bar_h = 16
    bar_x = (SCREEN_WIDTH - bar_w) // 2
    bar_y = 42
    hp_ratio = max(0, min(1, boss.hp / boss.max_hp))
    fill_w = int(bar_w * hp_ratio)
    fill_color = (210, 40, 70) if boss.hp <= boss.max_hp / 2 else (150, 40, 200)

    pygame.draw.rect(screen, (20, 20, 24), (bar_x, bar_y, bar_w, bar_h))
    pygame.draw.rect(screen, fill_color, (bar_x, bar_y, fill_w, bar_h))
    pygame.draw.rect(screen, (230, 230, 235), (bar_x, bar_y, bar_w, bar_h), 2)
    label_text = f"Boss {max(0, math.ceil(boss.hp))}/{boss.max_hp}"
    label = font.render(label_text, True, (255, 255, 255))
    render_text(label_text, (255, 255, 255), (bar_x + (bar_w - label.get_width()) // 2, bar_y + 18))


def draw_credits(player):
    global credits_scroll_y
    screen.fill((0, 0, 0))

    title_color = (180, 220, 255)
    text_color = (255, 255, 255)

    title_font = pygame.font.SysFont(None, 52)
    credit_font = pygame.font.SysFont(None, 28)
    small_font = pygame.font.SysFont(None, 22)
    lines = [
        ("Credits", credit_font, title_color),
        ("", credit_font, text_color),
        ("Game Design", credit_font, title_color),
        ("Will Briggs", credit_font, text_color),
        ("Programming:", credit_font, title_color),
        ("Will Briggs", credit_font, text_color),
        ("ChatGPT Codex", credit_font, text_color),
        ("Github Copilot", credit_font, text_color),
        ("Claude Code", credit_font, text_color),
        ("Enemy AI:", credit_font, title_color),
        (" Claude Code", credit_font, text_color),
        ("", credit_font, text_color),
        ("Final Stats", credit_font, title_color),
        ("", credit_font, text_color),
        (f"Deaths: {player.deaths}", credit_font, text_color),
        (f"Nuggets Found: {player.nuggets}/{TOTAL_NUGGETS}", credit_font, text_color),
        (f"Rooms Found: {len(player.rooms_found)}/{TOTAL_ROOMS}", credit_font, text_color),
        (f"Coins Collected: {player.coins_collected}", credit_font, text_color),
        (f"Things Purchased: {player.things_purchased}", credit_font, text_color),
        (f"Enemies Killed: {player.enemies_killed}", credit_font, text_color),
        (f"Sword Swings: {player.sword_swings}", credit_font, text_color),
        (f"Doors Unlocked: {player.doors_unlocked}", credit_font, text_color),
        ("", credit_font, text_color),
        ("Thanks for playing!", credit_font, (120, 255, 160)),
    ]

    line_gap = 24
    total_h = len(lines) * line_gap
    y = credits_scroll_y
    for text, used_font, color in lines:
        rendered = used_font.render(text, True, color)
        render_text(text, color, ((SCREEN_WIDTH - rendered.get_width()) // 2, int(y)), used_font)
        y += line_gap

    credits_scroll_y -= credits_scroll_speed
    if credits_scroll_y + total_h < -40:
        credits_scroll_y = SCREEN_HEIGHT + 40


def draw_credits_fade():
    fade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    fade.set_alpha(min(255, int(credits_fade_alpha)))
    fade.fill((0, 0, 0))
    screen.blit(fade, (0, 0))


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
        self.coins_collected = 0
        self.things_purchased = 0
        self.enemies_killed = 0
        self.sword_swings = 0
        self.doors_unlocked = 0
        self.rooms_found = {current_room_name}
        self.items = [False, False, False]  # 0: coin capacity upgrade, 1: speed boots, 2: raft
        self.coinCapacity = 50
        self.doorkeys = 0
        self.invulnerable = False
        self.noclip = False
        self.oroom = rooms.room_data["room1"]  # default respawn room
        self.oroom_name = "room1"

        # combat
        self.facing_x = 1.0
        self.facing_y = 0.0
        self.attack_state = 0  # 0=idle, 1=windup, 2=active swing, 3=recovery
        self.attack_timer = 0
        self.attack_hit = set()

        # boots
        self.boots_active = False

        # sword upgrades (levels)
        self.damage_level = 0
        self.cooldown_level = 0
        self.range_level = 0
        self.coin_level = 0

    def set_respawn(self, x, y):
        self.respawn_x = x
        self.respawn_y = y
        self.oroom = curroom
        self.oroom_name = current_room_name

    def die(self):
        global current_room_name, curroom, ROOM_WIDTH, ROOM_HEIGHT
        if self.invulnerable:
            return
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
        door_tiles = set()
        for cx, cy in corners:
            tx = int(cx // TILE_SIZE)
            ty = int(cy // TILE_SIZE)
            if 0 <= tx < ROOM_WIDTH and 0 <= ty < ROOM_HEIGHT:
                t = tile_type(curroom[ty][tx])
                if (t == 1 and not self.noclip) or (t == 12 and not self.items[2]):  # wall or water without raft
                    can_move = False
                    break
                if t == 14:  # locked door — block unless we have a key
                    if self.doorkeys > 0:
                        door_tiles.add((tx, ty))
                    else:
                        can_move = False
                        break
        if can_move:
            for tx, ty in door_tiles:
                if self.doorkeys > 0:
                    self.doorkeys -= 1
                    self.doors_unlocked += 1
                    curroom[ty][tx] = 0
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
        global shop_text, sign_text, in_shop_range, sword_menu_active, sword_menu_open
        shop_text = ""
        sign_text = ""
        sword_menu_active = False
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
                            old_coin = self.coin
                            curroom[r][c] = 0
                            self.coin = min(self.coinCapacity, self.coin + 1)
                            self.coins_collected += self.coin - old_coin
                        else:
                            shop_text = "Wallet is full"
                    elif t == 10:  # money bag
                        if self.coin < self.coinCapacity:
                            old_coin = self.coin
                            curroom[r][c] = 0
                            self.coin = min(self.coinCapacity, self.coin + 10)
                            self.coins_collected += self.coin - old_coin
                        else:
                            shop_text = "Wallet is full"
                    elif t == 11:  # orb
                        curroom[r][c] = 0
                        self.orbs += 1
                    elif t == 15:  # key
                        curroom[r][c] = 0
                        self.doorkeys += 1
                    elif t == 24:  # raft
                        curroom[r][c] = 0
                        self.items[2] = True
                    elif t == 20:  # pouch upgrade
                        shop_text = "Pouch Upgrade: Allows up to 200 coin storage.\nCost: 50 coins. Press 'J' to buy."
                        in_shop_range = True
                    elif t == 23:  # speed boots
                        shop_text = "Speed boots: Allow quick moving.\nCost: 100 coins. Press 'J' to buy."
                        in_shop_range = True
                    elif t == 25:  # raft purchase
                        shop_text = "Raft: Allows travel over water.\nCost: 100 coins. Press 'J' to buy."
                        in_shop_range = True
                    elif t == 27:  # sword shop
                        sword_menu_active = True
                        shop_text = "Sword upgrades: Press 'J' to open."
                    elif t == 26:  # sign
                        if isinstance(tile, list) and len(tile) > 1:
                            sign_text = tile[1]
        if not sword_menu_active:
            sword_menu_open = False

    def buy_sword_upgrade(self, upgrade_idx):
        global sword_menu_message, sword_menu_message_timer
        if upgrade_idx < 0 or upgrade_idx >= len(SWORD_UPGRADES):
            return
        name, cost, _ = SWORD_UPGRADES[upgrade_idx]
        levels = self.get_sword_upgrade_levels()
        if levels[upgrade_idx] >= SWORD_UPGRADE_MAX_LEVELS[upgrade_idx]:
            sword_menu_message = f"{name} is maxed."
            sword_menu_message_timer = 90
            return
        if self.coin >= cost:
            self.coin -= cost
            self.things_purchased += 1
            if upgrade_idx == 0:
                self.damage_level += 1
            elif upgrade_idx == 1:
                self.range_level += 1
            elif upgrade_idx == 2:
                self.cooldown_level += 1
            elif upgrade_idx == 3:
                self.coin_level += 1
            sword_menu_message = f"Upgraded {name}!"
        else:
            sword_menu_message = "Not enough coins."
        sword_menu_message_timer = 90

    def get_sword_upgrade_levels(self):
        self.clamp_sword_upgrade_levels()
        return [self.damage_level, self.range_level, self.cooldown_level, self.coin_level]

    def clamp_sword_upgrade_levels(self):
        self.damage_level = min(self.damage_level, SWORD_UPGRADE_MAX_LEVELS[0])
        self.range_level = min(self.range_level, SWORD_UPGRADE_MAX_LEVELS[1])
        self.cooldown_level = min(self.cooldown_level, SWORD_UPGRADE_MAX_LEVELS[2])
        self.coin_level = min(self.coin_level, SWORD_UPGRADE_MAX_LEVELS[3])

    def max_debug_items(self):
        self.items[0] = True
        self.items[1] = True
        self.items[2] = True
        self.coinCapacity = 200
        self.coin = self.coinCapacity
        self.damage_level = SWORD_UPGRADE_MAX_LEVELS[0]
        self.range_level = SWORD_UPGRADE_MAX_LEVELS[1]
        self.cooldown_level = SWORD_UPGRADE_MAX_LEVELS[2]
        self.coin_level = SWORD_UPGRADE_MAX_LEVELS[3]
        self.clamp_sword_upgrade_levels()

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
                            self.things_purchased += 1
                            self.coinCapacity = 200
                            curroom[r][c] = 0
                    elif t == 23:  # speed boots
                        if self.coin >= 100 and not self.items[1]:
                            self.coin -= 100
                            self.items[1] = True
                            self.things_purchased += 1
                            curroom[r][c] = 0
                    elif t == 25:  # raft purchase
                        if self.coin >= 100 and not self.items[2]:
                            self.coin -= 100
                            self.items[2] = True
                            self.things_purchased += 1
                            curroom[r][c] = 0
                        # Old nugget purchase kept for reference:
                        # if self.coin >= 100:
                        #     self.coin -= 100
                        #     self.nuggets += 1
                        #     curroom[r][c] = 0

    def update_facing(self):
        if self.attack_state != 0:
            return
        if self.vx != 0 or self.vy != 0:
            mag = math.hypot(self.vx, self.vy)
            self.facing_x = self.vx / mag
            self.facing_y = self.vy / mag

    def _get_attack_timer(self, base):
        cooldown_mult = 1.0 - self.cooldown_level * 0.03
        return max(1, int(base * cooldown_mult))

    def get_attack_range(self):
        return 60 * (1 + self.range_level * 0.04)

    def start_attack(self):
        if self.attack_state == 0:
            self.attack_state = 1
            self.attack_timer = self._get_attack_timer(3)
            self.attack_hit = set()
            self.sword_swings += 1

    def update_attack(self, enemies):
        if self.attack_state == 0:
            return
        self.attack_timer -= 1
        if self.attack_timer <= 0:
            if self.attack_state == 1:
                self.attack_state = 2
                self.attack_timer = self._get_attack_timer(8)
            elif self.attack_state == 2:
                self.attack_state = 3
                self.attack_timer = self._get_attack_timer(18)
            else:
                self.attack_state = 0
        if self.attack_state == 2:
            self._hit_enemies(enemies)

    def _hit_enemies(self, enemies):
        cx = self.x + self.w / 2
        cy = self.y + self.h / 2
        range_val = self.get_attack_range()
        for e in enemies:
            if not e.alive or id(e) in self.attack_hit:
                continue
            if isinstance(e, BossSlime):
                ex = max(e.x, min(cx, e.x + e.w))
                ey = max(e.y, min(cy, e.y + e.h))
            else:
                ex = e.x + e.w / 2
                ey = e.y + e.h / 2
            dx = ex - cx
            dy = ey - cy
            dist = math.hypot(dx, dy)
            if dist > range_val or dist < 1:
                continue
            if (dx / dist) * self.facing_x + (dy / dist) * self.facing_y > 0.4:
                damage_mult = 1 + self.damage_level * 0.4
                e.take_damage((dx / dist) * 8, (dy / dist) * 8, damage_mult)
                self.attack_hit.add(id(e))

    def draw_sword(self):
        if self.attack_state != 2:
            return
        active_duration = self._get_attack_timer(8)
        progress = 1 - (self.attack_timer / active_duration)
        base = math.atan2(self.facing_y, self.facing_x)
        start_deg = -60
        swept = progress * 120
        cx = self.x + self.w / 2 - camera_x
        cy = self.y + self.h / 2 - camera_y
        range_val = self.get_attack_range()
        # Filled wedge showing swept area
        points = [(cx, cy)]
        ang = start_deg
        while ang <= start_deg + swept:
            a = base + math.radians(ang)
            points.append((cx + math.cos(a) * range_val, cy + math.sin(a) * range_val))
            ang += 6
        a = base + math.radians(start_deg + swept)
        points.append((cx + math.cos(a) * range_val, cy + math.sin(a) * range_val))
        if len(points) >= 3:
            pygame.draw.polygon(screen, (200, 200, 200), points)
        # Bright leading edge
        tip_x = cx + math.cos(a) * (range_val + 5)
        tip_y = cy + math.sin(a) * (range_val + 5)
        pygame.draw.line(screen, (255, 255, 255), (cx, cy), (tip_x, tip_y), 4)


class Slime:
    IDLE, TELEGRAPH, HOP = 0, 1, 2

    def __init__(self, x, y, is_key_slime=False, slime_id=None):
        self.x = x
        self.y = y
        self.w = 32
        self.h = 28
        self.hp = 3
        self.alive = True
        self.looted = False
        self.is_key_slime = is_key_slime
        self.slime_id = slime_id
        self.state = Slime.IDLE
        self.state_timer = 0
        self.hop_vx = 0.0
        self.hop_vy = 0.0
        self.kb_vx = 0.0
        self.kb_vy = 0.0
        self.kb_timer = 0
        self.flash_timer = 0

    def update(self, player):
        if not self.alive:
            return
        if self.flash_timer > 0:
            self.flash_timer -= 1

        if self.kb_timer > 0:
            self._try_move(self.kb_vx, self.kb_vy)
            self.kb_vx *= 0.75
            self.kb_vy *= 0.75
            self.kb_timer -= 1
            return

        self.state_timer += 1
        if self.state == Slime.IDLE:
            if self.state_timer >= 50:
                self.state = Slime.TELEGRAPH
                self.state_timer = 0
        elif self.state == Slime.TELEGRAPH:
            if self.state_timer == 1:
                dx = (player.x + player.w / 2) - (self.x + self.w / 2)
                dy = (player.y + player.h / 2) - (self.y + self.h / 2)
                d = max(1.0, math.hypot(dx, dy))
                self.hop_vx = (dx / d) * 4
                self.hop_vy = (dy / d) * 4
            if self.state_timer >= 15:
                self.state = Slime.HOP
                self.state_timer = 0
        elif self.state == Slime.HOP:
            self._try_move(self.hop_vx, self.hop_vy)
            if self.state_timer >= 15:
                self.state = Slime.IDLE
                self.state_timer = 0

    def _try_move(self, dx, dy):
        nx = self.x + dx
        ny = self.y + dy
        if not self._blocked(nx, self.y):
            self.x = nx
        if not self._blocked(self.x, ny):
            self.y = ny

    def _blocked(self, x, y):
        for cx, cy in ((x, y), (x + self.w - 1, y), (x, y + self.h - 1), (x + self.w - 1, y + self.h - 1)):
            tx = int(cx // TILE_SIZE)
            ty = int(cy // TILE_SIZE)
            if not (0 <= tx < ROOM_WIDTH and 0 <= ty < ROOM_HEIGHT):
                return True
            t = tile_type(curroom[ty][tx])
            if t == 1 or t == 12:
                return True
        return False

    def take_damage(self, kbx, kby, damage_mult=1.0):
        self.hp -= damage_mult
        self.flash_timer = 6
        if self.hp <= 0:
            self.alive = False
            return
        self.kb_vx = kbx
        self.kb_vy = kby
        self.kb_timer = 8
        self.state = Slime.IDLE
        self.state_timer = 0

    def overlaps(self, px, py, pw, ph):
        return (self.x < px + pw and self.x + self.w > px and
                self.y < py + ph and self.y + self.h > py)

    def draw(self):
        if not self.alive:
            return
        squish = 1.0
        body_color = (40, 200, 60)
        if self.flash_timer > 0:
            body_color = (255, 255, 255)
        elif self.state == Slime.TELEGRAPH:
            squish = 1.0 - 0.45 * (self.state_timer / 15)
            body_color = (30, 140, 40)
        bh = max(6, int(self.h * squish))
        by = int(self.y + self.h - bh)
        pygame.draw.ellipse(screen, body_color, (int(self.x - camera_x), by - camera_y, self.w, bh))
        if squish > 0.55:
            ey = by - camera_y + int(bh * 0.4)
            pygame.draw.circle(screen, (255, 255, 255), (int(self.x - camera_x + 10), ey), 3)
            pygame.draw.circle(screen, (255, 255, 255), (int(self.x - camera_x + 22), ey), 3)
            pygame.draw.circle(screen, (0, 0, 0), (int(self.x - camera_x + 10), ey), 1)
            pygame.draw.circle(screen, (0, 0, 0), (int(self.x - camera_x + 22), ey), 1)


class BossSlime(Slime):
    def __init__(self, x, y, boss_id=None):
        super().__init__(x, y)
        self.w = 72
        self.h = 63
        self.hp = 150
        self.max_hp = 150
        self.boss_id = boss_id
        self.combo_hops_remaining = 0
        self.combo_pause_timer = 0

    def _attack_timer(self, base):
        if self.hp <= self.max_hp / 2:
            return max(1, int(base / 1.75))
        return base

    def _hop_timer(self, base):
        if self.hp <= self.max_hp / 2:
            return max(1, int(base * 1.35))
        return base

    def _special_attack_chance(self):
        if self.hp <= self.max_hp / 2:
            return 0.20
        return 0.10

    def update(self, player):
        if not self.alive:
            return
        if self.flash_timer > 0:
            self.flash_timer -= 1

        if self.kb_timer > 0:
            self._try_move(self.kb_vx, self.kb_vy)
            self.kb_vx *= 0.75
            self.kb_vy *= 0.75
            self.kb_timer -= 1
            return

        if self.combo_pause_timer > 0:
            self.combo_pause_timer -= 1
            if self.combo_pause_timer == 0:
                self._start_hop_at_player(player, 6)
                self.state = Slime.HOP
                self.state_timer = 0
            return

        self.state_timer += 1
        if self.state == Slime.IDLE:
            if self.state_timer >= self._attack_timer(50):
                self.combo_hops_remaining = 5 if random.random() < self._special_attack_chance() else 0
                self.state = Slime.TELEGRAPH
                self.state_timer = 0
        elif self.state == Slime.TELEGRAPH:
            if self.state_timer == 1:
                speed = 6 if self.combo_hops_remaining > 0 else 4
                self._start_hop_at_player(player, speed)
            telegraph_time = self._attack_timer(8 if self.combo_hops_remaining > 0 else 15)
            if self.state_timer >= telegraph_time:
                self.state = Slime.HOP
                self.state_timer = 0
        elif self.state == Slime.HOP:
            self._try_move(self.hop_vx, self.hop_vy)
            hop_time = self._hop_timer(8 if self.combo_hops_remaining > 0 else 15)
            if self.state_timer >= hop_time:
                if self.combo_hops_remaining > 1:
                    self.combo_hops_remaining -= 1
                    self.combo_pause_timer = self._attack_timer(4)
                    self.state = Slime.TELEGRAPH
                    self.state_timer = 0
                else:
                    self.combo_hops_remaining = 0
                    self.state = Slime.IDLE
                    self.state_timer = 0

    def _start_hop_at_player(self, player, speed):
        dx = (player.x + player.w / 2) - (self.x + self.w / 2)
        dy = (player.y + player.h / 2) - (self.y + self.h / 2)
        d = max(1.0, math.hypot(dx, dy))
        self.hop_vx = (dx / d) * speed
        self.hop_vy = (dy / d) * speed

    def take_damage(self, kbx, kby, damage_mult=1.0):
        if self.hp <= self.max_hp / 2:
            damage_mult *= 1.35
        self.hp -= damage_mult
        self.flash_timer = 6
        if self.hp <= 0:
            self.alive = False

    def draw(self):
        if not self.alive:
            return
        squish = 1.0
        body_color = (150, 40, 200)
        if self.flash_timer > 0:
            body_color = (255, 255, 255)
        elif self.combo_hops_remaining > 0:
            body_color = (220, 40, 80)
        elif self.state == Slime.TELEGRAPH:
            squish = 1.0 - 0.45 * (self.state_timer / 15)
            body_color = (100, 30, 150)
        bh = max(6, int(self.h * squish))
        by = int(self.y + self.h - bh)
        pygame.draw.ellipse(screen, body_color, (int(self.x - camera_x), by - camera_y, self.w, bh))
        if squish > 0.55:
            ey = by - camera_y + int(bh * 0.25)
            left_eye_x = int(self.x - camera_x + self.w / 2 - 6)
            right_eye_x = int(self.x - camera_x + self.w / 2 + 6)
            pygame.draw.circle(screen, (255, 255, 255), (left_eye_x, ey), 3)
            pygame.draw.circle(screen, (255, 255, 255), (right_eye_x, ey), 3)
            pygame.draw.circle(screen, (0, 0, 0), (left_eye_x, ey), 1)
            pygame.draw.circle(screen, (0, 0, 0), (right_eye_x, ey), 1)


def spawn_slimes_for_room(room):
    out = []
    for r in range(len(room)):
        for c in range(len(room[0])):
            tile = room[r][c]
            if tile_type(tile) == 30:
                is_key = isinstance(tile, list) and len(tile) > 1 and tile[1]
                slime_id = (current_room_name, r, c)
                if is_key and slime_id in defeated_key_slimes:
                    is_key = False
                out.append(Slime(c * TILE_SIZE + (TILE_SIZE - 32) // 2,
                                 r * TILE_SIZE + (TILE_SIZE - 28) // 2,
                                 is_key_slime=is_key,
                                 slime_id=slime_id))
            elif tile_type(tile) == 31:
                boss_id = (current_room_name, r, c)
                if boss_id not in defeated_bosses:
                    out.append(BossSlime(c * TILE_SIZE + (TILE_SIZE - 72) // 2,
                                         r * TILE_SIZE + (TILE_SIZE - 63) // 2,
                                         boss_id=boss_id))
    return out


def teleport_player_to_room(player, room_name):
    global current_room_name, curroom, ROOM_WIDTH, ROOM_HEIGHT, enemies
    current_room_name = room_name
    curroom = rooms.room_data[current_room_name]
    ROOM_WIDTH = len(curroom[0])
    ROOM_HEIGHT = len(curroom)
    player.x = (SCREEN_WIDTH - player.w) // 2
    player.y = (SCREEN_HEIGHT - player.h) // 2
    player.vx = 0
    player.vy = 0
    player.rooms_found.add(current_room_name)
    enemies = spawn_slimes_for_room(curroom)


def set_current_boss_health(hp):
    for enemy in enemies:
        if isinstance(enemy, BossSlime) and enemy.alive:
            enemy.hp = max(1, min(enemy.max_hp, hp))
            enemy.flash_timer = 6
            return True
    return False


TILE_SIZE = 48
ROOM_WIDTH = len(curroom[0])
ROOM_HEIGHT = len(curroom)

camera_x = 0
camera_y = 0

spawn_x = (SCREEN_WIDTH - 48) // 2
spawn_y = (SCREEN_HEIGHT - 48) // 2
p1 = Player(spawn_x, spawn_y)

defeated_key_slimes = set()
defeated_bosses = set()
enemies = spawn_slimes_for_room(curroom)

running = True
while running:
    prev_room = current_room_name
    in_shop_range = False
    p1.clamp_sword_upgrade_levels()
    # events (closing window, etc.)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and (
            event.key == pygame.K_F11 or
            (event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and event.mod & pygame.KMOD_ALT)
        ):
            set_fullscreen(not fullscreen)
        elif event.type == pygame.TEXTINPUT and command_panel_active:
            if event.text == "/" and command_text == "/":
                pass
            elif event.text.isprintable():
                command_text += event.text
        elif event.type == pygame.KEYDOWN:
            if credits_active and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_ESCAPE):
                credits_active = False
            elif command_panel_active:
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    run_command(command_text, p1)
                    command_panel_active = False
                    command_text = ""
                elif event.key == pygame.K_ESCAPE:
                    command_panel_active = False
                    command_text = ""
                elif event.key == pygame.K_BACKSPACE:
                    command_text = command_text[:-1]
                    if command_text == "":
                        command_panel_active = False
            elif event.key == pygame.K_SLASH:
                command_panel_active = True
                command_text = "/"
                command_lines = []
            elif event.key == pygame.K_1:
                teleport_player_to_room(p1, "corr2")
                p1.invulnerable = True
                loot_text = "Corr2 + invulnerable!"
                loot_timer = 120
            elif event.key == pygame.K_2:
                p1.max_debug_items()
                loot_text = "Debug maxed!"
                loot_timer = 120
            elif event.key == pygame.K_3:
                loot_text = "Boss HP set to 75!" if set_current_boss_health(75) else "No boss here."
                loot_timer = 120
            elif event.key == pygame.K_4:
                loot_text = "Boss HP set to 1!" if set_current_boss_health(1) else "No boss here."
                loot_timer = 120
            if sword_menu_open:
                if event.key in (pygame.K_w, pygame.K_UP):
                    sword_menu_selected = (sword_menu_selected - 1) % len(SWORD_UPGRADES)
                elif event.key in (pygame.K_s, pygame.K_DOWN):
                    sword_menu_selected = (sword_menu_selected + 1) % len(SWORD_UPGRADES)
                elif event.key in (pygame.K_j, pygame.K_RETURN, pygame.K_KP_ENTER):
                    p1.buy_sword_upgrade(sword_menu_selected)
                elif event.key in (pygame.K_ESCAPE, pygame.K_k):
                    sword_menu_open = False
            else:
                if event.key == pygame.K_j and sword_menu_active:
                    sword_menu_open = True
                elif event.key == pygame.K_o and p1.items[1]:
                    p1.boots_active = not p1.boots_active

    # key input (this is the important part)
    keys = pygame.key.get_pressed()

    # Reset velocity
    p1.vx = 0
    p1.vy = 0

    move_speed = p1.speed
    if p1.items[1] and p1.boots_active:
        move_speed = p1.speed * 2
    if p1.attack_state in (1, 2):
        move_speed = max(1, move_speed // 2)

    if not sword_menu_open and not command_panel_active:
        if keys[pygame.K_a]:
            p1.vx = -move_speed
        if keys[pygame.K_d]:
            p1.vx = move_speed
        if keys[pygame.K_w]:
            p1.vy = -move_speed
        if keys[pygame.K_s]:
            p1.vy = move_speed

        p1.update_facing()

        if keys[pygame.K_SPACE]:
            p1.start_attack()

        if keys[pygame.K_j] and not sword_menu_active:
            p1.check_shop_purchase()

    # draw

    clear_screen()
    draw_screen()
    for e in enemies:
        e.draw()
    p1.draw_player()
    p1.draw_sword()

    # draw UI
    # Black panel at top
    pygame.draw.rect(screen, (0, 0, 0), (0, 0, SCREEN_WIDTH, 35))
    # Stats text
    hud_x = 10
    hud_gap = 18
    hud_items = [
        (f"Coins: {p1.coin}/{p1.coinCapacity}", (255, 215, 0)),
        (f"Nuggets: {p1.nuggets}", (255, 255, 0)),
        (f"Keys: {p1.doorkeys}", (255, 255, 0)),
    ]
    for text, color in hud_items:
        rendered = font.render(text, True, color)
        render_text(text, color, (hud_x, 10))
        hud_x += rendered.get_width() + hud_gap
    # screen.blit(font.render(f"Items: P:{'Y' if p1.items[0] else 'N'} B:{'Y' if p1.items[1] else 'N'} R:{'Y' if p1.items[2] else 'N'}", True, (255, 255, 255)), (10, 30))

    draw_boss_bar(enemies)

    # Draw shop text if any
    if shop_text:
        lines = shop_text.split('\n')
        for i, line in enumerate(lines):
            render_text(line, (255, 255, 0), (10, 60 + i * 25))

    # Draw sign text box if any
    if sign_text:
        box_height = 60
        box_y = SCREEN_HEIGHT - box_height
        pygame.draw.rect(screen, (50, 50, 50), (10, box_y, SCREEN_WIDTH - 20, box_height))
        pygame.draw.rect(screen, (200, 200, 200), (10, box_y, SCREEN_WIDTH - 20, box_height), 2)
        lines = sign_text.split('\n')
        for i, line in enumerate(lines):
            render_text(line, (255, 255, 255), (20, box_y + 10 + i * 20))

    # Draw loot notification if any
    if loot_timer > 0:
        loot_color = (255, 255, 100) if "Key" in loot_text else (100, 255, 100)
        render_text(loot_text, loot_color, (SCREEN_WIDTH - 200, 10))
        loot_timer -= 1

    draw_command_panel()
    if command_message_timer > 0:
        command_message_timer -= 1

    draw_sword_menu(p1)
    if sword_menu_message_timer > 0:
        sword_menu_message_timer -= 1
    if credits_fade_active:
        draw_credits_fade()
    if credits_active:
        draw_credits(p1)

    # update

    if credits_fade_active:
        credits_fade_alpha += credits_fade_speed
        if credits_fade_alpha >= 255:
            credits_fade_alpha = 255
            credits_fade_active = False
            credits_active = True
            credits_scroll_y = SCREEN_HEIGHT + 40

    if not sword_menu_open and not command_panel_active and not credits_active and not credits_fade_active:
        p1.update()
        p1.check_respawn()
        p1.check_death()
    if not credits_active and not credits_fade_active:
        p1.check_collisions()

    if not sword_menu_open and not command_panel_active and not credits_active and not credits_fade_active:
        for e in enemies:
            e.update(p1)
        p1.update_attack(enemies)
        for e in enemies:
            if e.alive and e.overlaps(p1.x, p1.y, p1.w, p1.h):
                p1.die()
                break

        for e in enemies:
            if not e.alive and not e.looted:
                p1.enemies_killed += 1
                if e.is_key_slime:
                    p1.doorkeys += 1
                    loot_text = "Key!"
                    if e.slime_id:
                        defeated_key_slimes.add(e.slime_id)
                elif isinstance(e, BossSlime):
                    credits_fade_active = True
                    credits_fade_alpha = 0
                    coins_earned = 25 + p1.coin_level
                    old_coin = p1.coin
                    p1.coin = min(p1.coinCapacity, p1.coin + coins_earned)
                    p1.coins_collected += p1.coin - old_coin
                    loot_text = f"Boss defeated! +{coins_earned} coins!"
                    if e.boss_id:
                        defeated_bosses.add(e.boss_id)
                else:
                    coins_earned = random.randint(2, 4) + p1.coin_level
                    old_coin = p1.coin
                    p1.coin = min(p1.coinCapacity, p1.coin + coins_earned)
                    p1.coins_collected += p1.coin - old_coin
                    loot_text = f"+{coins_earned} coins!"
                e.looted = True
                loot_timer = 120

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
        p1.rooms_found.add(current_room_name)
        print(f"Switched to room: {current_room_name}")

    # update camera
    camera_x = max(0, min((ROOM_WIDTH * TILE_SIZE - SCREEN_WIDTH), p1.x - SCREEN_WIDTH // 2))
    camera_y = max(0, min((ROOM_HEIGHT * TILE_SIZE - SCREEN_HEIGHT), p1.y - SCREEN_HEIGHT // 2))

    if current_room_name != prev_room:
        enemies = spawn_slimes_for_room(curroom)

    present_screen()
    clock.tick(60)

pygame.quit()
