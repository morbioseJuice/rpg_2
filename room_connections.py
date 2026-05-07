import rooms

# Room positions in a grid (x, y coordinates)
room_positions = {
    "room1": (0, 0),
    "room2": (1, 0),  # room2 is to the right of room1
}

def find_2x1_doors(room_data):
    """Find all 2x1 doors in a room (2 tiles wide, 1 tile high)"""
    doors = []
    height = len(room_data)
    width = len(room_data[0]) if height > 0 else 0

    for y in range(height):
        for x in range(width - 1):  # -1 because we need 2 tiles
            # Check for horizontal 2x1 door (two adjacent door tiles)
            tile1 = room_data[y][x]
            tile2 = room_data[y][x + 1]

            # Check if both tiles are doors (type 4)
            if (isinstance(tile1, list) and tile1[0] == 4 and
                isinstance(tile2, list) and tile2[0] == 4):
                doors.append({
                    'position': (x, y),
                    'width': 2,
                    'height': 1,
                    'direction': 'horizontal'
                })

    return doors

def get_adjacent_room(current_room, door_position, door_direction):
    """Get the adjacent room for a door"""
    if current_room not in room_positions:
        return None

    current_pos = room_positions[current_room]
    height = len(rooms.room_data[current_room])
    width = len(rooms.room_data[current_room][0])

    x, y = door_position

    if door_direction == 'horizontal':
        if x == 0:  # Left edge
            adjacent_pos = (current_pos[0] - 1, current_pos[1])
        elif x + 2 >= width:  # Right edge
            adjacent_pos = (current_pos[0] + 1, current_pos[1])
        else:
            return None  # Door not on horizontal edge

        # Find room at adjacent position
        for room_name, pos in room_positions.items():
            if pos == adjacent_pos:
                return room_name

    return None

def calculate_spawn_position(target_room, door_position, door_direction):
    """Calculate where the player should spawn in the target room"""
    if target_room not in rooms.room_data:
        return (0, 0)

    target_height = len(rooms.room_data[target_room])
    target_width = len(rooms.room_data[target_room][0])

    x, y = door_position
    spawn_x = 2  # default
    spawn_y = 2  # default

    if door_direction == 'horizontal':
        # For horizontal doors, spawn on the opposite side
        if x == 0:  # Door on left, spawn on right
            spawn_x = target_width - 3  # Leave some margin
        else:  # Door on right, spawn on left
            spawn_x = 2  # Leave some margin

        if y == 0:  # Door on top, spawn below
            spawn_y = 2
        else:  # Door on bottom, spawn above
            spawn_y = target_height - 3

    return (spawn_x, spawn_y)

def connect_rooms():
    connections = {}
    for room_name, room_data in rooms.room_data.items():
        doors = find_2x1_doors(room_data)
        for door in doors:
            adjacent_room = get_adjacent_room(room_name, door['position'], door['direction'])
            if adjacent_room:
                spawn_pos = calculate_spawn_position(adjacent_room, door['position'], door['direction'])
                x, y = door['position']
                for dx in range(door['width']):
                    if isinstance(room_data[y][x + dx], list) and room_data[y][x + dx][0] == 4:
                        room_data[y][x + dx] = [4, adjacent_room, spawn_pos[0], spawn_pos[1]]
                key = f"{room_name}_{x}_{y}"
                connections[key] = {
                    'from_room': room_name,
                    'to_room': adjacent_room,
                    'door_pos': door['position'],
                    'spawn_pos': spawn_pos
                }
    return connections
