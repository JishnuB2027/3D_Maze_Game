from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import OpenGL.GLUT as GLUT
import math, random, time # Camerar variables
# Global contants
WIN_W, WIN_H = 1000, 800
ASPECT = WIN_W / WIN_H
#Maze er units
CELL = 100.0
MAZE_W = 31
MAZE_H = 31
PLAYER_RADIUS = 20.0
MAX_RAY_DIST = 1500.0
show_minimap = True
cheat_view = False
game_over = False
game_won = False
victory_message_shown = False  # Flag to prevent repeated victory messages

_last_time = None

player = {
    'pos': [CELL*1.5, CELL*1.5],
    'angle_deg': 0.0,
    'pitch_deg': 0.0,
    'speed': 220.0,
    'turn_speed': 120.0,
    'health': 100,}
# Input 
key_w = key_s = key_a = key_d = False
#viewmodel er state
VM_POS = [0.6, -0.55, -1.6]
VM_SCALE = 0.24
VM_YAW = -10.0
VM_PITCH = 6.0
recoil_pitch = 0.0
recoil_z = 0.0
recoil_t = 0.0
fire_cooldown = 0.0
muzzle_flash_t = 0.0
# Bullet ashar system
bullets = []  
BULLET_SPEED = 2000.0
BULLET_LIFETIME = 2.0 

# Enemy ashar system
enemies = []  # Active enemy er list
ENEMY_SPAWN_RATE = 3.0  # koy second por por spawn hobe
ENEMY_SPEED = 80.0
ENEMY_SIZE = 35.0  # Boro enemy jate easy target kora jai
enemy_spawn_timer = 0.0
score = 0  # Player er score

# Health kit ashar system
health_kits = []  # Active health kit er list
HEALTH_KIT_SPAWN_RATE = 8.0  # spawn hobe enemy theke kom
HEALTH_KIT_SIZE = 15.0  # Health kit boro size
HEALTH_KIT_HEAL = 5  # koto HP heal hobe prottek bar
health_kit_spawn_timer = 0.0

# Key ashar system
key_position = None  # Maze er moddhe key er position
has_key = False  # Player ki key collect korse?
KEY_SIZE = 30.0  # Key size boro dekhate
key_collected = False  # Key collect kora hoise kina

# Level 2 er key  system
key_positions_level2 = []  # Level 2 er jonno key er position list
key_positions_level3 = []  # Level 3 er jonno key er position list

# Coin ashar system
coins = []  # Active coin er list
coins_collected = 0  # Total koto coin collect hoise
max_health = 100  # Player er max health (upgrade hote pare)
COIN_SIZE = 8.0  # Coin er size
COIN_SPAWN_RATE = 3.0  # coin spawn hobe koy second por
COINS_FOR_UPGRADE = 25  # Health upgrade er jonno koto coin dorkar
HEALTH_UPGRADE_AMOUNT = 10  # Prottek upgrade e health barbe
coin_spawn_timer = 0.0

# Hazard howar system
spike_traps = []  # Level 1 er jonno spike trap
blade_traps = []  # Level 2 er jonno moving blade trap
SPIKE_DAMAGE = 15
BLADE_DAMAGE = 30
SPIKE_WARNING_TIME = 1.5  # Spike active howar age warning time
BLADE_SPEED = 20.0
hazard_spawn_timer = 0.0

game_paused = False  # Game pause er obostha

# Level er system
current_level = 1  # Ekhon kon level cholche
max_levels = 3     # Total 3 ta level - Level 1: Basic maze, Level 2: Boro maze, Level 3: Dragon's Hoard

# Player level system
player_level = 1           # Player er character level (1-5)
max_player_level = 5       # Max player level
enemies_killed = 0         # E level e koto enemy mara hoise
enemies_needed_for_levelup = [10, 15, 20, 25]  # Prottek level up er jonno dorkar enemy kill (1→2, 2→3, 3→4, 4→5)

# Level 2 difficulty settings
level2_maze_size = 41      # Level 2 te boro maze
level2_enemy_health = 2    # Enemy ke 2 hit lagbe
level2_enemy_spawn_rate = 1.5  # Duto gune fast spawn (half time e)
level2_health_kit_spawn_rate = 20.0  # Health kit onek kom spawn hobe (4x slower)
level2_enemy_speed_multiplier = 1.3  # Enemy 30% beshi fast
keys_needed_level2 = 2     # Level 2 te 2 ta key dorkar
keys_collected_level2 = 0  # Level 2 te collect kora key count

# Level 3 - Dragon's Hoard settings
level3_arena_size = 30     # Dragon chamber er size
level3_dragon_health = 5   # Dragon boss er HP 5
level3_dragon_size = 3.0   # Dragon normal enemy theke 3x boro
level3_fire_breath_damage = 25  # Dragon er agun damage
level3_treasure_count = 10 # Arena te koto treasure pile cover er jonno
keys_needed_level3 = 3     # Arena te 3 ta key dorkar
keys_collected_level3 = 0  # Level 3 e collect kora key count
dragon_awake = False       # Dragon surute ghumay thake
dragon_boss = None         # Dragon boss entity
dragon_breath_cooldown = 0 # Dragon attack er cooldown (dragon ball jonno)
dragon_balls = []          # Active dragon ball er list
treasure_piles = []        # Treasure pile er position gula cover er jonno

# View mode toggle
third_person = False  # 'P' press korle player model dekhabe (same gun dhore)

# Viewmodel pose
gun_sway_enabled = True
_sway_phase = 0.0
vm_sway_x = 0.0
vm_sway_y = 0.0
TILT_ROLL = -6.0   # z-axis e halka vitore ghorano
TILT_PITCH = -4.0  # x-axis e halka up tilt
TILT_YAW = 10.0    # y-axis e halka screen er dike ghorano

# Wall colors palette (high-contrast)
WALL_COLORS = [
    (0.75, 0.45, 0.20),  # warm brown
    (0.40, 0.65, 0.95),  # halka blue
    (0.60, 0.75, 0.30),  # greenish
    (0.85, 0.40, 0.60),  # pink/magenta
    (0.55, 0.80, 0.80),  # teal
    (0.95, 0.80, 0.35),  # yellow/orange
]
# Maze and geometry
maze = []           # 2D list: 1=wall, 0=path
wall_cells = []     # Wall er jonno (cx, cy) gula
exit_cell = (MAZE_W-2, MAZE_H-2)

# Camera related variable (template ache, direct use hoy na)
camera_pos = (0,500,500)
fovY = 120  # Field of view
GRID_LENGTH = 600  # Grid line er length
rand_var = 423

# Math helper function gula
def clamp(x, a, b):
    return a if x < a else b if x > b else x

def vec2_add(a, b):
    return [a[0]+b[0], a[1]+b[1]]

def vec2_sub(a, b):
    return [a[0]-b[0], a[1]-b[1]]

def vec2_len(v):
    return math.hypot(v[0], v[1])

def vec2_scale(v, s):
    return [v[0]*s, v[1]*s]

def yaw_to_dir(angle_deg):
    a = math.radians(angle_deg)
    return [math.cos(a), math.sin(a)]

def player_eye():
    # Player er chokh floor theke ekto upore
    return [player['pos'][0], player['pos'][1], 60.0]

# maze
def init_maze(width:int, height:int) -> None:
    global MAZE_W, MAZE_H, maze, wall_cells, exit_cell
    MAZE_W, MAZE_H = width|1, height|1  # always odd korte hobe
    maze[:] = generate_maze(MAZE_W, MAZE_H)
    build_wall_mesh_from_maze()
    exit_cell = (MAZE_W-2, MAZE_H-2)

def generate_maze(width:int, height:int) -> list:
    # Recursive backtracker odd grid e
    grid = [[1 for _ in range(width)] for _ in range(height)]
    sx, sy = 1, 1
    grid[sy][sx] = 0
    stack = [(sx, sy)]
    dirs = [(2,0),(-2,0),(0,2),(0,-2)]
    while stack:
        x, y = stack[-1]
        random.shuffle(dirs)
        moved = False
        for dx, dy in dirs:
            nx, ny = x+dx, y+dy
            if 1 <= nx < width-1 and 1 <= ny < height-1 and grid[ny][nx] == 1:
                grid[y+dy//2][x+dx//2] = 0
                grid[ny][nx] = 0
                stack.append((nx, ny))
                moved = True
                break
        if not moved:
            stack.pop()
    grid[1][1] = 0
    grid[height-2][width-2] = 0
    return grid

def build_wall_mesh_from_maze() -> None:
    global wall_cells
    wall_cells = []
    for cy in range(MAZE_H):
        for cx in range(MAZE_W):
            if maze[cy][cx] == 1:
                wall_cells.append((cx, cy))

def draw_world():
    if current_level == 3:
        # Level 3: Maze er jaygay dragon arena akbo
        draw_level3_arena()
        draw_treasure_piles()
        return
    
    # Level 1 & 2: Maze system aka
    # Floor
    glColor3f(0.18, 0.55, 0.25)
    w = MAZE_W*CELL
    h = MAZE_H*CELL
    glBegin(GL_QUADS)
    glVertex3f(0, 0, 0)
    glVertex3f(w, 0, 0)
    glVertex3f(w, h, 0)
    glVertex3f(0, h, 0)
    glEnd()
    # Walls 
    for cx, cy in wall_cells:
        x = cx*CELL
        y = cy*CELL
        z = 0
        sz = 120.0
        r,g,b = WALL_COLORS[(cx*7 + cy*13) % len(WALL_COLORS)]
        # Prottek wall cell er jonno tall block draw (cube moto)
        glBegin(GL_QUADS)
        # +X face
        glColor3f(r*0.95, g*0.95, b*0.95)
        glVertex3f(x+CELL, y, z)
        glVertex3f(x+CELL, y+CELL, z)
        glVertex3f(x+CELL, y+CELL, z+sz)
        glVertex3f(x+CELL, y, z+sz)
        # -X face
        glColor3f(r*0.80, g*0.80, b*0.80)
        glVertex3f(x, y, z)
        glVertex3f(x, y, z+sz)
        glVertex3f(x, y+CELL, z+sz)
        glVertex3f(x, y+CELL, z)
        # +Y face
        glColor3f(r*1.00, g*1.00, b*1.00)
        glVertex3f(x, y+CELL, z)
        glVertex3f(x+CELL, y+CELL, z)
        glVertex3f(x+CELL, y+CELL, z+sz)
        glVertex3f(x, y+CELL, z+sz)
        # -Y face
        glColor3f(r*0.85, g*0.85, b*0.85)
        glVertex3f(x, y, z)
        glVertex3f(x, y, z+sz)
        glVertex3f(x+CELL, y, z+sz)
        glVertex3f(x+CELL, y, z)
        # top
        glColor3f(r*1.10 if r*1.10<=1 else 1, g*1.10 if g*1.10<=1 else 1, b*1.10 if b*1.10<=1 else 1)
        glVertex3f(x, y, z+sz)
        glVertex3f(x+CELL, y, z+sz)
        glVertex3f(x+CELL, y+CELL, z+sz)
        glVertex3f(x, y+CELL, z+sz)
        glEnd()  
    draw_exit_door()

def draw_exit_door() -> None:
    #Maze er exit door
    # Exit ber kora
    door_x = exit_cell[0] * CELL
    door_y = exit_cell[1] * CELL
    door_z = 0
    door_height = 100.0
    door_width = CELL * 0.8  # Door cell er cheye slightly choto
    door_depth = 8.0
    
    glPushMatrix()
    glTranslatef(door_x + CELL * 0.1, door_y + CELL * 0.1, door_z)
    
    # Door frame draw 
    glColor3f(0.8, 0.6, 0.2)
    
    # Door frame - left pillar
    glBegin(GL_QUADS)
    # Front face
    glVertex3f(0, 0, 0)
    glVertex3f(6, 0, 0)
    glVertex3f(6, 0, door_height + 10)
    glVertex3f(0, 0, door_height + 10)
    # Right face
    glVertex3f(6, 0, 0)
    glVertex3f(6, door_depth, 0)
    glVertex3f(6, door_depth, door_height + 10)
    glVertex3f(6, 0, door_height + 10)
    # Back face
    glVertex3f(6, door_depth, 0)
    glVertex3f(0, door_depth, 0)
    glVertex3f(0, door_depth, door_height + 10)
    glVertex3f(6, door_depth, door_height + 10)
    # Left face
    glVertex3f(0, door_depth, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(0, 0, door_height + 10)
    glVertex3f(0, door_depth, door_height + 10)
    glEnd()
    
    # Door frame - right pillar
    glBegin(GL_QUADS)
    # Front face
    glVertex3f(door_width - 6, 0, 0)
    glVertex3f(door_width, 0, 0)
    glVertex3f(door_width, 0, door_height + 10)
    glVertex3f(door_width - 6, 0, door_height + 10)
    # Right face
    glVertex3f(door_width, 0, 0)
    glVertex3f(door_width, door_depth, 0)
    glVertex3f(door_width, door_depth, door_height + 10)
    glVertex3f(door_width, 0, door_height + 10)
    # Back face
    glVertex3f(door_width, door_depth, 0)
    glVertex3f(door_width - 6, door_depth, 0)
    glVertex3f(door_width - 6, door_depth, door_height + 10)
    glVertex3f(door_width, door_depth, door_height + 10)
    # Left face
    glVertex3f(door_width - 6, door_depth, 0)
    glVertex3f(door_width - 6, 0, 0)
    glVertex3f(door_width - 6, 0, door_height + 10)
    glVertex3f(door_width - 6, door_depth, door_height + 10)
    glEnd()
    
    # Door frame - top lintel
    glBegin(GL_QUADS)
    # Front face
    glVertex3f(0, 0, door_height)
    glVertex3f(door_width, 0, door_height)
    glVertex3f(door_width, 0, door_height + 10)
    glVertex3f(0, 0, door_height + 10)
    # Top face
    glVertex3f(0, 0, door_height + 10)
    glVertex3f(door_width, 0, door_height + 10)
    glVertex3f(door_width, door_depth, door_height + 10)
    glVertex3f(0, door_depth, door_height + 10)
    # Back face
    glVertex3f(door_width, door_depth, door_height)
    glVertex3f(0, door_depth, door_height)
    glVertex3f(0, door_depth, door_height + 10)
    glVertex3f(door_width, door_depth, door_height + 10)
    # Bottom face
    glVertex3f(0, door_depth, door_height)
    glVertex3f(door_width, door_depth, door_height)
    glVertex3f(door_width, 0, door_height)
    glVertex3f(0, 0, door_height)
    glEnd()
    
    # Door draw
    glColor3f(0.4, 0.2, 0.1)
    door_thickness = 4.0
    
    glBegin(GL_QUADS)
    # Door front face
    glVertex3f(8, 0, 2)
    glVertex3f(door_width - 8, 0, 2)
    glVertex3f(door_width - 8, 0, door_height - 2)
    glVertex3f(8, 0, door_height - 2)
    
    # Door back face
    glVertex3f(door_width - 8, door_thickness, 2)
    glVertex3f(8, door_thickness, 2)
    glVertex3f(8, door_thickness, door_height - 2)
    glVertex3f(door_width - 8, door_thickness, door_height - 2)
    
    # Left edge
    glVertex3f(8, 0, 2)
    glVertex3f(8, door_thickness, 2)
    glVertex3f(8, door_thickness, door_height - 2)
    glVertex3f(8, 0, door_height - 2)
    
    # Right edge
    glVertex3f(door_width - 8, door_thickness, 2)
    glVertex3f(door_width - 8, 0, 2)
    glVertex3f(door_width - 8, 0, door_height - 2)
    glVertex3f(door_width - 8, door_thickness, door_height - 2)
    
    # Top edge
    glVertex3f(8, 0, door_height - 2)
    glVertex3f(door_width - 8, 0, door_height - 2)
    glVertex3f(door_width - 8, door_thickness, door_height - 2)
    glVertex3f(8, door_thickness, door_height - 2)
    
    # Bottom edge
    glVertex3f(8, door_thickness, 2)
    glVertex3f(door_width - 8, door_thickness, 2)
    glVertex3f(door_width - 8, 0, 2)
    glVertex3f(8, 0, 2)
    glEnd()
    
    # Door handle draw
    glColor3f(1.0, 0.8, 0.2)
    glPushMatrix()
    glTranslatef(door_width - 15, 1, door_height * 0.5)
    gluSphere(gluNewQuadric(), 3.0, 8, 8)
    glPopMatrix()
    
    # Door e decorative panels
    glColor3f(0.3, 0.15, 0.08)  # Darker
    
    # Upper panel
    glBegin(GL_QUADS)
    glVertex3f(12, 0.5, door_height * 0.6)
    glVertex3f(door_width - 12, 0.5, door_height * 0.6)
    glVertex3f(door_width - 12, 0.5, door_height - 6)
    glVertex3f(12, 0.5, door_height - 6)
    glEnd()
    
    # Lower panel
    glBegin(GL_QUADS)
    glVertex3f(12, 0.5, 6)
    glVertex3f(door_width - 12, 0.5, 6)
    glVertex3f(door_width - 12, 0.5, door_height * 0.4)
    glVertex3f(12, 0.5, door_height * 0.4)
    glEnd()
    
    # Door frame e bright yellow ajet bujha jay
    glColor3f(1.0, 1.0, 0.0)  
    
    # Yellow corner markers aka
    glPushMatrix()
    glTranslatef(-2, -2, door_height + 5)
    glutSolidCube(4)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(door_width + 2, -2, door_height + 5)
    glutSolidCube(4)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(-2, door_depth + 2, door_height + 5)
    glutSolidCube(4)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(door_width + 2, door_depth + 2, door_height + 5)
    glutSolidCube(4)
    glPopMatrix()
    
    glPopMatrix()

# Player r camera
def handle_collisions(next_pos) -> tuple:
    # Wall er vitore jete badha; axes alada check kore sliding moto handle
    x, y = next_pos
    px, py = player['pos']
    r = PLAYER_RADIUS
    # try X
    nx = x
    if _collides(nx, py, r):
        nx = px
    # try Y
    ny = y
    if _collides(nx, ny, r):
        ny = py
    return (nx, ny)

def _collides(x, y, r) -> bool:
    # Cheat mode thakle wall er vitor diye jawa jabe
    if cheat_view:
        return False
    
    if current_level == 3:
        # Level 3: Arena collision check
        px, py = player['pos']
        arena_size = level3_arena_size * CELL
        
        # Arena boundary check
        if x < CELL or x > arena_size - CELL or y < CELL or y > arena_size - CELL:
            return True
        
        # Treasure piles er sathe collision check
        player_radius = r
        for pile in treasure_piles:
            pile_x, pile_y = pile[0], pile[1]
            distance = math.sqrt((x - pile_x)**2 + (y - pile_y)**2)
            if distance < CELL * 0.6 + player_radius:
                return True
        
        return False
 
    # Levels 1 & 2: Use maze collision detection
    # sample four corners of player circle's AABB
    pts = [(x-r, y-r), (x+r, y-r), (x+r, y+r), (x-r, y+r)]
    for px, py in pts:
        cx = int(px//CELL)
        cy = int(py//CELL)
        if cx < 0 or cy < 0 or cx >= MAZE_W or cy >= MAZE_H:
            return True
        if maze[cy][cx] == 1:
            return True
    return False

def move_player(forward:float) -> None:
    if game_over or game_won:
        return
    dir2 = yaw_to_dir(player['angle_deg'])
    delta = vec2_scale(dir2, forward)
    nx, ny = handle_collisions((player['pos'][0]+delta[0], player['pos'][1]+delta[1]))
    player['pos'][0], player['pos'][1] = nx, ny

def turn_player(deg:float) -> None:
    player['angle_deg'] = (player['angle_deg'] + deg) % 360.0

def update_player(dt:float) -> None:
    if game_over or game_won:
        return
    turn = 0.0
    if key_a: turn += player['turn_speed']*dt
    if key_d: turn -= player['turn_speed']*dt
    if turn:
        turn_player(turn)
    # movement
    move = 0.0
    if key_w: move += player['speed']*dt
    if key_s: move -= player['speed']*dt
    if move:
        move_player(move)

def setup_fp_camera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(80.0, ASPECT, 0.1, 4000.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    eye = player_eye()
    yaw = math.radians(player['angle_deg'])
    pitch = math.radians(player['pitch_deg'])
    # Forward vector
    dirx = math.cos(yaw)*math.cos(pitch)
    diry = math.sin(yaw)*math.cos(pitch)
    dirz = math.sin(pitch)
    # Camera ke ektu pichone nie asha head position mimic korar jonno
    back = 6.0
    eye_x = eye[0] - math.cos(yaw)*back
    eye_y = eye[1] - math.sin(yaw)*back
    eye_z = eye[2]
    cx = eye_x + dirx
    cy = eye_y + diry
    cz = eye_z + dirz
    gluLookAt(eye_x, eye_y, eye_z, cx, cy, cz, 0, 0, 1)

def setup_tp_camera():
    # third-eye view
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(80.0, ASPECT, 0.1, 4000.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    px, py = player['pos']
    eye_z = 200.0  # uporer camera position
    yaw = math.radians(player['angle_deg'])
    fwdx, fwdy = math.cos(yaw), math.sin(yaw)
    # Player er pichone camera place
    eye_x = px - fwdx*300.0  # dure pichone
    eye_y = py - fwdy*300.0  
    # Player shmane ek point e takano
    cx = px + fwdx*100.0
    cy = py + fwdy*100.0
    cz = 60.0  # chokh er level thik kora
    gluLookAt(eye_x, eye_y, eye_z, cx, cy, cz, 0, 0, 1)

#Gun & Hud
def render_gun_mesh(outline:bool=False, override_color=None, scale:float=1.0, include_accents:bool=True) -> None:

    bx, by, bz = 0.36, 0.12, 0.12  # gun half-size of body
    glPushMatrix()
    glScalef(scale, scale, scale)

    # Body
    if override_color is not None:
        glColor3f(*override_color)
    else:
        glColor3f(0.28, 0.28, 0.33)
    glBegin(GL_QUADS)
    # +X
    glVertex3f(bx, -by, -bz); glVertex3f(bx,  by, -bz); glVertex3f(bx,  by,  bz); glVertex3f(bx, -by,  bz)
    # -X
    glVertex3f(-bx, -by, -bz); glVertex3f(-bx, -by,  bz); glVertex3f(-bx,  by,  bz); glVertex3f(-bx,  by, -bz)
    # +Y
    glVertex3f(-bx,  by, -bz); glVertex3f( bx,  by, -bz); glVertex3f( bx,  by,  bz); glVertex3f(-bx,  by,  bz)
    # -Y
    glVertex3f(-bx, -by, -bz); glVertex3f(-bx, -by,  bz); glVertex3f( bx, -by,  bz); glVertex3f( bx, -by, -bz)
    # +Z
    glVertex3f(-bx, -by,  bz); glVertex3f( bx, -by,  bz); glVertex3f( bx,  by,  bz); glVertex3f(-bx,  by,  bz)
    # -Z
    glVertex3f(-bx, -by, -bz); glVertex3f(-bx,  by, -bz); glVertex3f( bx,  by, -bz); glVertex3f( bx, -by, -bz)
    glEnd()

    if not outline and override_color is None and include_accents:
        # Gun er upor e shine strip add 
        glColor3f(0.65, 0.65, 0.70)
        glBegin(GL_QUADS)
        glVertex3f(-bx*0.9,  by*0.9,  bz)
        glVertex3f( bx*0.9,  by*0.9,  bz)
        glVertex3f( bx*0.9,  by*0.7,  bz)
        glVertex3f(-bx*0.9,  by*0.7,  bz)
        glEnd()

    # Grip
    glPushMatrix()
    glTranslatef(-0.18, -0.18, 0.0)
    glRotatef(-20, 0, 0, 1)
    gx, gy, gz = 0.12, 0.22, 0.10
    if override_color is not None:
        glColor3f(*override_color)
    else:
        glColor3f(0.18, 0.15, 0.13)
    glBegin(GL_QUADS)
    # +X
    glVertex3f(gx, -gy, -gz); glVertex3f(gx,  gy, -gz); glVertex3f(gx,  gy,  gz); glVertex3f(gx, -gy,  gz)
    # -X
    glVertex3f(-gx, -gy, -gz); glVertex3f(-gx, -gy,  gz); glVertex3f(-gx,  gy,  gz); glVertex3f(-gx,  gy, -gz)
    # +Y
    glVertex3f(-gx,  gy, -gz); glVertex3f( gx,  gy, -gz); glVertex3f( gx,  gy,  gz); glVertex3f(-gx,  gy,  gz)
    # -Y
    glVertex3f(-gx, -gy, -gz); glVertex3f(-gx, -gy,  gz); glVertex3f( gx, -gy,  gz); glVertex3f( gx, -gy, -gz)
    # +Z
    glVertex3f(-gx, -gy,  gz); glVertex3f( gx, -gy,  gz); glVertex3f( gx,  gy,  gz); glVertex3f(-gx,  gy,  gz)
    # -Z
    glVertex3f(-gx, -gy, -gz); glVertex3f(-gx,  gy, -gz); glVertex3f( gx,  gy, -gz); glVertex3f( gx, -gy, -gz)
    glEnd()
    glPopMatrix()

    # Barrel along -Z
    glPushMatrix()
    glTranslatef(0.0, 0.08, -bz)
    glRotatef(180, 1, 0, 0)
    if override_color is not None:
        glColor3f(*override_color)
    else:
        glColor3f(0.08, 0.08, 0.10)
    quad = gluNewQuadric()
    barrel_len = 0.62 if outline else 0.60
    tip_len = 0.07 if outline else 0.06
    base_r = 0.048 if outline else 0.042
    tip_r1 = 0.034 if outline else 0.03
    tip_r2 = 0.032 if outline else 0.028
    gluCylinder(quad, base_r, base_r, barrel_len, 12, 1)
    glTranslatef(0, 0, barrel_len)
    gluCylinder(quad, tip_r1, tip_r2, tip_len, 10, 1)
    glPopMatrix()

    if not outline and override_color is None and include_accents:
        # Daan pashe ekta accent strip add
        glColor3f(0.10, 0.9, 0.95)
        glBegin(GL_QUADS)
        ax = bx + 0.001
        glVertex3f(ax, -by*0.25, -bz*0.25)
        glVertex3f(ax,  by*0.25, -bz*0.25)
        glVertex3f(ax,  by*0.25,  bz*0.25)
        glVertex3f(ax, -by*0.25,  bz*0.25)
        glEnd()

        # Muzzle ring accent
        glPushMatrix()
        glTranslatef(0.0, 0.08, -(bz - 0.001))
        glRotatef(180, 1, 0, 0)
        glColor3f(0.95, 0.95, 0.98)
        ring = gluNewQuadric()
        gluCylinder(ring, 0.050, 0.050, 0.005, 16, 1)
        glPopMatrix()
    glPopMatrix()

def draw_gun_hud() -> None:
    # Camera space e gun ke draw kora
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    # Steady placement: Anchor bottom-right
    base_x = 0.62
    base_y = -0.82
    sway_x = vm_sway_x if gun_sway_enabled else 0.0
    bob_y = vm_sway_y if gun_sway_enabled else 0.0
    glTranslatef(base_x + sway_x, base_y + bob_y, -0.90 + recoil_z)
    # Slightly larger scale for better visibility
    glScalef(0.60, 0.60, 0.60)
    # Natural handheld tilt (roll, pitch, yaw)
    glRotatef(TILT_ROLL, 0, 0, 1)
    glRotatef(TILT_PITCH, 1, 0, 0)
    glRotatef(TILT_YAW, 0, 1, 0)

    # Viewmodel arms draw korbo gun er age jate gun overlay kore
    glPushMatrix()
    # Left arm
    glPushMatrix()
    glTranslatef(-0.25, -0.05, 0.06)
    glRotatef(180, 1, 0, 0)  
    glRotatef(-12, 1, 0, 0)  
    glRotatef(10, 0, 1, 0)   
    glColor3f(0.45, 0.55, 0.72)  
    ql = gluNewQuadric()
    gluCylinder(ql, 0.12, 0.11, 0.46, 12, 1)
    glTranslatef(0, 0, 0.46)
    glColor3f(0.92, 0.80, 0.68)  # hand
    gluCylinder(ql, 0.11, 0.11, 0.12, 12, 1)
    # simple palm block for visibility
    glPushMatrix()
    glTranslatef(0, 0, 0.10)
    glColor3f(0.92, 0.80, 0.68)
    glScalef(0.18, 0.12, 0.10)
    glutSolidCube(1.0)
    glPopMatrix()
    glPopMatrix()
    # Right arm
    glPushMatrix()
    glTranslatef(0.18, -0.06, 0.08)
    glRotatef(180, 1, 0, 0)
    glRotatef(-12, 1, 0, 0)
    glRotatef(-10, 0, 1, 0)
    glColor3f(0.45, 0.55, 0.72)
    qr = gluNewQuadric()
    gluCylinder(qr, 0.12, 0.11, 0.46, 12, 1)
    glTranslatef(0, 0, 0.46)
    glColor3f(0.92, 0.80, 0.68)
    gluCylinder(qr, 0.11, 0.11, 0.12, 12, 1)
    glPushMatrix()
    glTranslatef(0, 0, 0.10)
    glColor3f(0.92, 0.80, 0.68)
    glScalef(0.18, 0.12, 0.10)
    glutSolidCube(1.0)
    glPopMatrix()
    glPopMatrix()
    glPopMatrix()

    # For muzzle flash placement
    bz = 0.12
    render_gun_mesh(outline=True, override_color=(0.0, 0.0, 0.0), scale=1.08, include_accents=True)
    render_gun_mesh(outline=False, override_color=None, scale=1.0, include_accents=True)
    if muzzle_flash_t > 0.0:
        glPushMatrix()
        glTranslatef(0.0, 0.08, -(bz + 0.60 + 0.06))
        glColor3f(1.0, 0.8, 0.2)
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0,0,0)
        for i in range(9):
            ang = (i/8.0)*2.0*math.pi
            r = 0.35 if i % 2 == 0 else 0.15
            glVertex3f(math.cos(ang)*r, math.sin(ang)*r, 0)
        glEnd()
        glPopMatrix()
    glPopMatrix()

def draw_hud_arms_only() -> None:
    # arms HUD e draw korbo
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glTranslatef(0.62, -0.82, -0.90)
    glScalef(0.60, 0.60, 0.60)
    glRotatef(TILT_ROLL, 0, 0, 1)
    glRotatef(TILT_PITCH, 1, 0, 0)
    glRotatef(TILT_YAW, 0, 1, 0)
    # Left
    glPushMatrix()
    glTranslatef(-0.25, -0.05, 0.06)
    glRotatef(180, 1, 0, 0)
    glRotatef(-12, 1, 0, 0)
    glRotatef(10, 0, 1, 0)
    glColor3f(0.45, 0.55, 0.72)
    ql = gluNewQuadric()
    gluCylinder(ql, 0.12, 0.11, 0.46, 12, 1)
    glTranslatef(0, 0, 0.46)
    glColor3f(0.92, 0.80, 0.68)
    gluCylinder(ql, 0.11, 0.11, 0.12, 12, 1)
    glPopMatrix()
    # Right
    glPushMatrix()
    glTranslatef(0.18, -0.06, 0.08)
    glRotatef(180, 1, 0, 0)
    glRotatef(-12, 1, 0, 0)
    glRotatef(-10, 0, 1, 0)
    glColor3f(0.45, 0.55, 0.72)
    qr = gluNewQuadric()
    gluCylinder(qr, 0.12, 0.11, 0.46, 12, 1)
    glTranslatef(0, 0, 0.46)
    glColor3f(0.92, 0.80, 0.68)
    gluCylinder(qr, 0.11, 0.11, 0.12, 12, 1)
    glPopMatrix()
    glPopMatrix()

def draw_player_world() -> None:    
    if not third_person:
        return
    x, y = player['pos']
    glPushMatrix()
    glTranslatef(x, y, 0)
    # Add 90 degrees to make the player face forward instead of right
    glRotatef(player['angle_deg'] + 90, 0, 0, 1)

    # Head
    glPushMatrix()
    glColor3f(0.0, 0.0, 0.0)
    glTranslatef(0, 0, 65)
    gluSphere(gluNewQuadric(), 8, 16, 16)
    glPopMatrix()

    # Body
    glPushMatrix()
    glColor3f(0.3, 0.6, 0.2)
    glTranslatef(0, 0, 45)
    glScalef(0.8, 0.6, 1.6)
    glutSolidCube(15)
    glPopMatrix()

    # Legs
    glPushMatrix()
    glColor3f(0.0, 0.0, 0.8)
    glTranslatef(-5, 0, 18)
    glScalef(0.4, 0.4, 1.2)
    glutSolidCube(18)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0.0, 0.0, 0.8)
    glTranslatef(5, 0, 18)
    glScalef(0.4, 0.4, 1.2)
    glutSolidCube(18)
    glPopMatrix()

    # Arms
    glPushMatrix()
    glColor3f(0.9, 0.75, 0.6)
    glTranslatef(-8, 0, 48)
    glRotatef(90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 4, 4, 15, 12, 1)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0.9, 0.75, 0.6)
    glTranslatef(8, 0, 48)
    glRotatef(90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 4, 4, 15, 12, 1)
    glPopMatrix()

    # dan hat e gun 
    glPushMatrix()
    glTranslatef(12, 6, 48)  # Adjusted position closer to right hand
    glRotatef(-90, 0, 1, 0)  # map gun -Z to +X (forward direction)
    if muzzle_flash_t > 0.0:
        glPushMatrix()
        glTranslatef(0.0, 0.08, -(0.12 + 0.60 + 0.06))
        glColor3f(1.0, 0.8, 0.2)
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0,0,0)
        for i in range(9):
            ang = (i/8.0)*2.0*math.pi
            r = 0.35 if i % 2 == 0 else 0.15
            glVertex3f(math.cos(ang)*r, math.sin(ang)*r, 0)
        glEnd()
        glPopMatrix()
    render_gun_mesh(outline=True, override_color=(0,0,0), scale=0.4, include_accents=False)
    render_gun_mesh(outline=False, override_color=None, scale=0.35, include_accents=True)
    glPopMatrix()
    glPopMatrix()

def animate_gun(dt:float, moving:bool, firing:bool) -> None:
    global recoil_pitch, recoil_z, recoil_t, fire_cooldown, muzzle_flash_t
    global _sway_phase, vm_sway_x, vm_sway_y
    if fire_cooldown > 0.0:
        fire_cooldown = max(0.0, fire_cooldown - dt)
    if recoil_t > 0.0:
        k = min(1.0, dt/0.12)
        recoil_pitch -= recoil_pitch*k
        recoil_z -= recoil_z*k
        recoil_t = max(0.0, recoil_t - dt)
    # Flash timer
    if muzzle_flash_t > 0.0:
        muzzle_flash_t = max(0.0, muzzle_flash_t - dt)
    if gun_sway_enabled:
        speed = 8.0 if moving else 4.0
        _sway_phase = (_sway_phase + dt * speed) % (2.0*math.pi)
        amp_x = 0.03 if moving else 0.0
        amp_y = 0.012 if moving else 0.0
        vm_sway_x = math.sin(_sway_phase) * amp_x
        vm_sway_y = abs(math.sin(_sway_phase*2.0)) * amp_y * -1.0  # downward on steps
    else:
        vm_sway_x = 0.0
        vm_sway_y = 0.0

def shoot() -> None:
    global fire_cooldown, recoil_pitch, recoil_z, recoil_t, muzzle_flash_t, bullets
    if game_over or game_won:
        return
    if fire_cooldown > 0.0:
        return
    
    # Player er aim theke shooting direction neya
    eye = player_eye()
    yaw = math.radians(player['angle_deg'])
    pitch = math.radians(player['pitch_deg'])
    
    # player er direction
    dirx = math.cos(yaw) * math.cos(pitch)
    diry = math.sin(yaw) * math.cos(pitch)
    dirz = math.sin(pitch)
    
    # Bullet er shuru position muzzle theke neya
    start_offset = 15.0  # Reduce offset 
    bullet_start_x = eye[0] + dirx * start_offset
    bullet_start_y = eye[1] + diry * start_offset
    bullet_start_z = eye[2] + dirz * start_offset
    # bullet banano
    bullet_lifetime = BULLET_LIFETIME * 3.0 if current_level == 3 else BULLET_LIFETIME
    
    bullet = {
        'pos': [bullet_start_x, bullet_start_y, bullet_start_z],
        'dir': [dirx, diry, dirz],
        'lifetime': bullet_lifetime
    }
    bullets.append(bullet)
    
    # Raycast kore wall er distance check
    _ = raycast([eye[0], eye[1], eye[2]], [dirx, diry, dirz], MAX_RAY_DIST)
    # recoil
    recoil_pitch += 3.0
    recoil_z += 0.08
    recoil_t = 0.12
    fire_cooldown = 0.18
    muzzle_flash_t = 0.06

def raycast(origin, dir, max_dist:float) -> dict:
    # 2D DDA use kore wall hit distance ber kora 
    ox, oy, oz = origin
    dx, dy, dz = dir
    invlen = 1.0 / max(1e-6, math.hypot(dx, dy))
    rdx, rdy = dx*invlen, dy*invlen
    # grid cell
    cx = int(ox//CELL)
    cy = int(oy//CELL)
    step_x = 1 if rdx > 0 else -1
    step_y = 1 if rdy > 0 else -1
    next_x = (cx + (1 if rdx > 0 else 0)) * CELL
    next_y = (cy + (1 if rdy > 0 else 0)) * CELL
    if rdx != 0:
        t_max_x = (next_x - ox) / rdx
        t_delta_x = CELL / abs(rdx)
    else:
        t_max_x = float('inf'); t_delta_x = float('inf')
    if rdy != 0:
        t_max_y = (next_y - oy) / rdy
        t_delta_y = CELL / abs(rdy)
    else:
        t_max_y = float('inf'); t_delta_y = float('inf')

    wall_hit_dist = max_dist
    while True:
        if t_max_x < t_max_y:
            cx += step_x
            t = t_max_x; t_max_x += t_delta_x
        else:
            cy += step_y
            t = t_max_y; t_max_y += t_delta_y
        if t < 0:  # behind
            continue
        if t > max_dist:
            break
        if cx < 0 or cy < 0 or cx >= MAZE_W or cy >= MAZE_H:
            break
        if maze[cy][cx] == 1:
            wall_hit_dist = t
            break

    if wall_hit_dist < max_dist:
        return {'hit': True, 'pos': [ox+dx*wall_hit_dist, oy+dy*wall_hit_dist, oz+dz*wall_hit_dist]}
    return {'hit': False}

def update_bullets(dt: float) -> None:
    global bullets
    for bullet in bullets[:]:  # Safe bhabe iterate korar jonno list copy
        # Level 3 dragon combat er jonno enhanced bullet speed
        bullet_speed = BULLET_SPEED * 1.5 if current_level == 3 else BULLET_SPEED
        
        # Bullet move koro
        bullet['pos'][0] += bullet['dir'][0] * bullet_speed * dt
        bullet['pos'][1] += bullet['dir'][1] * bullet_speed * dt
        bullet['pos'][2] += bullet['dir'][2] * bullet_speed * dt
        
        # Lifetime komay
        bullet['lifetime'] -= dt
        
        # Check koro bullet wall e lagse kina
        x, y = bullet['pos'][0], bullet['pos'][1]
        cx = int(x // CELL)
        cy = int(y // CELL)
        if (cx < 0 or cy < 0 or cx >= MAZE_W or cy >= MAZE_H or 
            (0 <= cy < MAZE_H and 0 <= cx < MAZE_W and maze[cy][cx] == 1)):
            bullets.remove(bullet)
        # Remove koro jodi lifetime expire hoy
        elif bullet['lifetime'] <= 0:
            bullets.remove(bullet)

def draw_bullets() -> None:
    for bullet in bullets:
        glPushMatrix()
        glTranslatef(bullet['pos'][0], bullet['pos'][1], bullet['pos'][2])
        glColor3f(1.0, 0.0, 0.0)  
        gluSphere(gluNewQuadric(), 4.0, 8, 8)  
        glPopMatrix()

def spawn_enemy() -> None:
    global enemies
    px, py = player['pos']
    yaw = math.radians(player['angle_deg'])  
    # Valid location pabar jonno multiple spawn attempt
    for attempt in range(10): 
        distance = random.uniform(200, 400)  
        enemy_x = px + math.cos(yaw) * distance
        enemy_y = py + math.sin(yaw) * distance
        
        # Enemy size consider kore improved collision detection
        enemy_radius = ENEMY_SIZE * 0.5  # Half enemy size radius
        
        if is_position_valid_for_enemy(enemy_x, enemy_y, enemy_radius):
            # Current level onujayi enemy stats set koro
            if current_level == 3:
                # Level 3: Regular enemy nai, sudhu dragon boss
                return  # Dragon arena te regular enemies spawn koro na
            elif current_level == 2:
                enemy_health = level2_enemy_health
                enemy_speed = ENEMY_SPEED * level2_enemy_speed_multiplier
            else:
                enemy_health = 1
                enemy_speed = ENEMY_SPEED * 0.7
            
            enemy = {
                'pos': [enemy_x, enemy_y, ENEMY_SIZE * 0.6],  # Slightly elevated better visibility
                'health': enemy_health,
                'max_health': enemy_health,  # Hit indication er jonno max health track koro
                'speed': enemy_speed,
                'angle': 0.0  # Facing angle in degrees
            }
            enemies.append(enemy)
            level_info = f" (Level {current_level} - {enemy_health} HP)" if current_level == 2 else ""
            # print(f"Large monster spawned: {enemy_x:.1f}, {enemy_y:.1f}{level_info}")  # Debug print - DISABLED
            return  
        else:
            # Onno random location try koro
            distance = random.uniform(150, 500)
            angle_offset = random.uniform(-math.pi/2, math.pi/2)  # Random angle spread
            enemy_x = px + math.cos(yaw + angle_offset) * distance
            enemy_y = py + math.sin(yaw + angle_offset) * distance
    
    # print("Could not find valid spawn location for enemy")  # Debug print - DISABLED

def spawn_health_kit() -> None:
    global health_kits
    # Valid spawn location pabar jonno multiple try
    for attempt in range(10):
        # Maze er random location pick kore
        cx = random.randint(1, MAZE_W - 2)
        cy = random.randint(1, MAZE_H - 2)
        
        # Dekhe ekhane wall nai
        if maze[cy][cx] == 0:
            kit_x = cx * CELL + CELL * 0.5  # Cell er center
            kit_y = cy * CELL + CELL * 0.5
            
            health_kit = {
                'pos': [kit_x, kit_y, HEALTH_KIT_SIZE * 0.5],  # Ground e half-height offset
                'rotation': 0.0  # Spinning animation er jonno
            }
            health_kits.append(health_kit)
            # print(f"Health kit spawned at: {kit_x:.1f}, {kit_y:.1f}")  # Debug print - DISABLED
            break

def spawn_key() -> None:
    global key_position
    if key_position is not None:  # Key already spawned
        return
        
    # Maze er far half e key spawn kore
    for attempt in range(20):
        # Far half er random location
        cx = random.randint(MAZE_W // 2, MAZE_W - 2)
        cy = random.randint(MAZE_H // 2, MAZE_H - 2)
        
        # Check kore open space and exit na hoy
        if maze[cy][cx] == 0 and (cx, cy) != exit_cell:
            key_x = cx * CELL + CELL * 0.5  # Cell er center
            key_y = cy * CELL + CELL * 0.5
            
            key_position = [key_x, key_y, KEY_SIZE * 0.5]
            # print(f"Key spawned at: {key_x:.1f}, {key_y:.1f}")  # Debug print - DISABLED
            break

def spawn_multiple_keys(num_keys: int) -> None:
    global key_positions_level2
    key_positions_level2 = []  # Initialize multiple keys list
    
    for key_num in range(num_keys):
        # Proti key alada area te spawn koro
        for attempt in range(20):
            # Maze ke section e divide koro
            if key_num == 0:
                # First key bottom-right quadrant
                cx = random.randint(MAZE_W // 2, level2_maze_size - 2)
                cy = random.randint(MAZE_H // 2, level2_maze_size - 2)
            else:
                # Second key top-left quadrant
                cx = random.randint(2, level2_maze_size // 2)
                cy = random.randint(2, level2_maze_size // 2)
            
            # Open space and onno key occupied na thakle
            if (maze[cy][cx] == 0 and (cx, cy) != exit_cell and 
                not any(abs(pos[0] - cx * CELL) < CELL and abs(pos[1] - cy * CELL) < CELL 
                       for pos in key_positions_level2)):
                
                key_x = cx * CELL + CELL * 0.5
                key_y = cy * CELL + CELL * 0.5
                key_positions_level2.append([key_x, key_y, KEY_SIZE * 0.5])
                # print(f"Key {key_num + 1} spawned at: {key_x:.1f}, {key_y:.1f}")  # Debug print - DISABLED
                break

def spawn_keys_level3(num_keys: int) -> None:
    global key_positions_level3
    key_positions_level3 = []  # Initialize multiple keys list
    arena_size = level3_arena_size
    
    for key_num in range(num_keys):
        # Proti key arena er different area te spawn
        for attempt in range(20):
            # Arena edge er kache spawn kore
            if key_num == 0:
                # First key top-left corner
                cx = random.randint(2, arena_size // 3)
                cy = random.randint(2, arena_size // 3)
            elif key_num == 1:
                # Second key top-right corner
                cx = random.randint(2 * arena_size // 3, arena_size - 2)
                cy = random.randint(2, arena_size // 3)
            else:
                # Third key bottom area
                cx = random.randint(arena_size // 4, 3 * arena_size // 4)
                cy = random.randint(2 * arena_size // 3, arena_size - 2)
            
            # Center and onno key er kache na thakle
            center_x, center_y = arena_size // 2, arena_size // 2
            distance_from_center = math.sqrt((cx - center_x)**2 + (cy - center_y)**2)
            
            if (distance_from_center > 6 and  # Dragon er kache nai
                not any(abs(pos[0] - cx * CELL) < CELL * 2 and abs(pos[1] - cy * CELL) < CELL * 2 
                       for pos in key_positions_level3)):  
                key_x = cx * CELL + CELL * 0.5
                key_y = cy * CELL + CELL * 0.5
                key_positions_level3.append([key_x, key_y, KEY_SIZE * 0.5])
                # print(f"Dragon Arena Key {key_num + 1} spawned at: {key_x:.1f}, {key_y:.1f}")  # Debug print - DISABLED
                break

def init_hazards() -> None:
    global spike_traps, blade_traps
    
    if current_level == 1:
        # Level 1: Spike traps - static, predictable
        spike_traps = []
        available_positions = []
        
        for x in range(1, MAZE_W - 1):
            for y in range(1, MAZE_H - 1):
                if maze[y][x] == 0:  # Empty cell
                    # Player start, exit, and key position avoid koro
                    if (x, y) != (1, 1) and (x, y) != exit_cell:
                        available_positions.append((x, y))
        
        num_spikes = random.randint(8, 10)
        if len(available_positions) >= num_spikes:
            spike_positions = random.sample(available_positions, num_spikes)
            for x, y in spike_positions:
                spike_traps.append({
                    'x': x * CELL + CELL * 0.5,
                    'y': y * CELL + CELL * 0.5,
                    'z': 0,
                    'state': 'hidden',  # hidden, warning, active, retracting
                    'timer': random.uniform(2.0, 8.0),  # Activation er age time
                    'warning_timer': 0,
                    'active_timer': 0,
                    'cycle_time': random.uniform(4.0, 7.0)  # Full cycle time
                })
    
    elif current_level == 2:
        # Level 2: Moving blade traps - dynamic, dangerous
        blade_traps = []
        
        # Corridor along blade traps create koro
        corridors = []
        maze_size = level2_maze_size
        
        # Horizontal corridor khuja
        for y in range(1, maze_size - 1):
            corridor_start = None
            for x in range(1, maze_size - 1):
                if maze[y][x] == 0:  # Empty cell
                    if corridor_start is None:
                        corridor_start = x
                else:
                    if corridor_start is not None and x - corridor_start >= 4:
                        corridors.append({
                            'start_x': corridor_start,
                            'end_x': x - 1,
                            'y': y,
                            'direction': 'horizontal'
                        })
                    corridor_start = None        
        # Vertical corridor khuja
        for x in range(1, maze_size - 1):
            corridor_start = None
            for y in range(1, maze_size - 1):
                if maze[y][x] == 0:  # Empty cell
                    if corridor_start is None:
                        corridor_start = y
                else:
                    if corridor_start is not None and y - corridor_start >= 4:
                        corridors.append({
                            'start_y': corridor_start,
                            'end_y': y - 1,
                            'x': x,
                            'direction': 'vertical'
                        })
                    corridor_start = None
        
        # Blade traps create koro kichu corridor e
        num_blades = min(2, len(corridors))  # 4 theke 2 reduce kora hoise easy navigation er jonno
        if corridors and num_blades > 0:
            selected_corridors = random.sample(corridors, num_blades)
            
            for i, corridor in enumerate(selected_corridors):
                if corridor['direction'] == 'horizontal':
                    # safe passage er jonno boro gap
                    corridor_length = corridor['end_x'] - corridor['start_x']
                    if corridor_length >= 8:  # Only long corridor use
                        # Blade move korbe corridor er middle 40%, ends e boro safe zone
                        safe_zone = corridor_length * 0.3 
                        blade_start = corridor['start_x'] + safe_zone
                        blade_end = corridor['end_x'] - safe_zone
                        
                        blade_x = blade_start * CELL + CELL * 0.5
                        blade_y = corridor['y'] * CELL + CELL * 0.5
                        
                        blade_traps.append({
                            'x': blade_x,
                            'y': blade_y,
                            'z': 15,
                            'start_x': blade_start * CELL + CELL * 0.5,
                            'end_x': blade_end * CELL + CELL * 0.5,
                            'direction': 'horizontal',
                            'speed': BLADE_SPEED * random.uniform(0.4, 0.6),  
                            'moving_right': True,
                            'pause_timer': 0,
                            'pause_duration': random.uniform(2.5, 4.0), 
                            'is_paused': False
                        })
                else:
                    corridor_length = corridor['end_y'] - corridor['start_y']
                    if corridor_length >= 8:  # Only long corridor use
                        # Blade move korbe corridor er middle 40%, ends e boro safe zone
                        safe_zone = corridor_length * 0.3 
                        blade_start = corridor['start_y'] + safe_zone
                        blade_end = corridor['end_y'] - safe_zone
                        
                        blade_x = corridor['x'] * CELL + CELL * 0.5
                        blade_y = blade_start * CELL + CELL * 0.5
                        
                        blade_traps.append({
                            'x': blade_x,
                            'y': blade_y,
                            'z': 15,
                            'start_y': blade_start * CELL + CELL * 0.5,
                            'end_y': blade_end * CELL + CELL * 0.5,
                            'direction': 'vertical',
                            'speed': BLADE_SPEED * random.uniform(0.4, 0.6),  # Slow speed
                            'moving_down': True,
                            'pause_timer': 0,
                            'pause_duration': random.uniform(2.5, 4.0),  # Long pause
                            'is_paused': False
                        })
    
    elif current_level == 3:
        # Level 3: Dragon's Hoard - traditional hazards nai
        spike_traps = []
        blade_traps = []
        init_level3_arena()
        spawn_dragon_boss()

def spawn_coin() -> None:
    global coins, coin_spawn_timer    
    available_positions = []
    
    if current_level == 3:
        # Level 3: Arena - player and dragon er kache nai
        arena_size = level3_arena_size
        for x in range(2, arena_size - 2):
            for y in range(2, arena_size - 2):
                px, py = x * CELL + CELL * 0.5, y * CELL + CELL * 0.5
                player_x, player_y = player['pos']
                
                # Player er kache 3 cell er beshi dure
                distance_to_player = math.sqrt((px - player_x)**2 + (py - player_y)**2)
                
                # Dragon er kache (arena center) 5 cell er beshi dure
                center_x = (arena_size // 2) * CELL
                center_y = (arena_size // 2) * CELL
                distance_to_center = math.sqrt((px - center_x)**2 + (py - center_y)**2)
                
                if distance_to_player > CELL * 3 and distance_to_center > CELL * 5:
                    available_positions.append((px, py))
    else:
        # Level 1 & 2: Maze system use koro
        maze_size = level2_maze_size if current_level == 2 else MAZE_W
        
        for x in range(1, maze_size - 1):
            for y in range(1, maze_size - 1):
                if maze[y][x] == 0: 
                    px, py = x * CELL + CELL * 0.5, y * CELL + CELL * 0.5
                    player_x, player_y = player['pos']                    
                    # Player er kache 3 cell er beshi dure
                    distance = math.sqrt((px - player_x)**2 + (py - player_y)**2)
                    if distance > CELL * 3:
                        available_positions.append((px, py))
    
    if available_positions:
        px, py = random.choice(available_positions)
        coins.append({
            'x': px,
            'y': py,
            'z': COIN_SIZE,
            'rotation': 0,
            'collected': False
        })

def update_hazards(dt: float) -> None:
    global spike_traps, blade_traps, player
    
    if current_level == 1:
        # Spike traps update koro
        for spike in spike_traps:
            if spike['state'] == 'hidden':
                spike['timer'] -= dt
                if spike['timer'] <= 0:
                    spike['state'] = 'warning'
                    spike['warning_timer'] = SPIKE_WARNING_TIME
            
            elif spike['state'] == 'warning':
                spike['warning_timer'] -= dt
                if spike['warning_timer'] <= 0:
                    spike['state'] = 'active'
                    spike['active_timer'] = 1.0  # Spikes 1 second active thakbe
            
            elif spike['state'] == 'active':
                spike['active_timer'] -= dt
                
                # Player damage check koro (cheat mode na thakle)
                if not cheat_view:
                    px, py = player['pos']
                    spike_x, spike_y = spike['x'], spike['y']
                    distance = math.sqrt((px - spike_x)**2 + (py - spike_y)**2)
                    
                    if distance < CELL * 0.4:  # Player spike er upor
                        # Spike damage 1 second e ekbar apply koro
                        if not hasattr(spike, 'last_damage_time'):
                            spike['last_damage_time'] = 0
                        
                        current_time = time.time()
                        if current_time - spike['last_damage_time'] >= 1.0:  # 1 second cooldown
                            player['health'] -= SPIKE_DAMAGE
                            spike['last_damage_time'] = current_time
                            if player['health'] <= 0:
                                player['health'] = 0
                
                if spike['active_timer'] <= 0:
                    spike['state'] = 'retracting'
                    spike['active_timer'] = 0.5  # Retraction time
            
            elif spike['state'] == 'retracting':
                spike['active_timer'] -= dt
                if spike['active_timer'] <= 0:
                    spike['state'] = 'hidden'
                    spike['timer'] = spike['cycle_time']  # Cycle reset
    
    elif current_level == 2:
        # Moving blade traps update koro, pause mechanic soho
        for blade in blade_traps:
            # Pause timer handle koro
            if blade['is_paused']:
                blade['pause_timer'] -= dt
                if blade['pause_timer'] <= 0:
                    blade['is_paused'] = False
            else:
                # Blade move koro
                if blade['direction'] == 'horizontal':
                    if blade['moving_right']:
                        blade['x'] += blade['speed'] * dt
                        if blade['x'] >= blade['end_x']:
                            blade['x'] = blade['end_x']
                            blade['moving_right'] = False
                            # End position e pause start koro
                            blade['is_paused'] = True
                            blade['pause_timer'] = blade['pause_duration']
                    else:
                        blade['x'] -= blade['speed'] * dt
                        if blade['x'] <= blade['start_x']:
                            blade['x'] = blade['start_x']
                            blade['moving_right'] = True
                            # Start position e pause start koro
                            blade['is_paused'] = True
                            blade['pause_timer'] = blade['pause_duration']
                
                else:  # vertical
                    if blade['moving_down']:
                        blade['y'] += blade['speed'] * dt
                        if blade['y'] >= blade['end_y']:
                            blade['y'] = blade['end_y']
                            blade['moving_down'] = False
                            # End position e pause start koro
                            blade['is_paused'] = True
                            blade['pause_timer'] = blade['pause_duration']
                    else:
                        blade['y'] -= blade['speed'] * dt
                        if blade['y'] <= blade['start_y']:
                            blade['y'] = blade['start_y']
                            blade['moving_down'] = True
                            # Start position e pause start koro
                            blade['is_paused'] = True
                            blade['pause_timer'] = blade['pause_duration']
            
            # Player damage check koro (cheat mode na thakle)
            if not cheat_view:
                px, py = player['pos']
                blade_x, blade_y = blade['x'], blade['y']
                distance = math.sqrt((px - blade_x)**2 + (py - blade_y)**2)
                
                if distance < CELL * 0.6:  # Blade diye hit
                    if not hasattr(blade, 'last_damage_time'):
                        blade['last_damage_time'] = 0
                    
                    current_time = time.time()
                    if current_time - blade['last_damage_time'] >= 0.5:  # 0.5 sec cooldown
                        player['health'] -= BLADE_DAMAGE
                        blade['last_damage_time'] = current_time
                        if player['health'] <= 0:
                            player['health'] = 0
                        # Player blade theke push koro, multiple hit prevent
                        dx = px - blade_x
                        dy = py - blade_y
                        if abs(dx) > abs(dy):
                            player['pos'][0] += CELL * 0.5 * (1 if dx > 0 else -1)
                        else:
                            player['pos'][1] += CELL * 0.5 * (1 if dy > 0 else -1)
    
    elif current_level == 3:
        # Level 3: Dragon AI update koro ar proximity awake check koro
        update_dragon_ai()
        wake_dragon_proximity() 

def check_coin_pickups() -> None:
    global coins, coins_collected, max_health, player
    
    for coin in coins[:]:
        # Coin ar player distance calculate koro
        px, py = player['pos']
        
        # 2 ta coin structure handle koro
        if 'x' in coin:
            dx = coin['x'] - px
            dy = coin['y'] - py
        elif 'pos' in coin:
            dx = coin['pos'][0] - px
            dy = coin['pos'][1] - py
        else:
            continue  
        
        # Horizontal distance pickup er jonno
        horizontal_distance = math.sqrt(dx*dx + dy*dy)
        
        # Pickup range
        pickup_radius = COIN_SIZE * 2.5
        
        if horizontal_distance < pickup_radius:
            # Coin pickup 
            try:
                if coin in coins:
                    coins.remove(coin)
                coins_collected += 1
                print(f"💰 Coin collected! Total: {coins_collected}")
                
                # Health upgrade
                if coins_collected % COINS_FOR_UPGRADE == 0:
                    old_max_health = max_health
                    max_health += HEALTH_UPGRADE_AMOUNT
                    # Player ke full heal koro
                    player['health'] = max_health
                    upgrade_level = coins_collected // COINS_FOR_UPGRADE
                    print(f"🏆 HEALTH UPGRADE! Max HP: {old_max_health} → {max_health} (Upgrade #{upgrade_level})")
                    
            except ValueError:
                pass

def draw_coins() -> None:
    current_time = time.time()
    
    for coin in coins:
        glPushMatrix()
        
        # Duto coin structure handle koro
        if 'x' in coin:
            glTranslatef(coin['x'], coin['y'], coin['z'])
        elif 'pos' in coin:
            glTranslatef(coin['pos'][0], coin['pos'][1], coin['pos'][2])
        else:
            glPopMatrix()
            continue  # Malformed coin skip
        
        # Spin effect jonno rotate koro
        spin_speed = 180  
        rotation = (current_time * spin_speed + coin['rotation']) % 360
        glRotatef(rotation, 0, 0, 1)  # Z-axis e spin
        
        # Slight bobbing motion add koro
        bob_height = math.sin(current_time * 4 + coin['rotation'] * 0.01) * COIN_SIZE * 0.1
        glTranslatef(0, 0, bob_height)    
        glColor3f(1.0, 0.84, 0.0)  # coin gold color
        
        # Main coin body 
        glPushMatrix()
        glRotatef(90, 1, 0, 0)  # Coin flat koro
        quad1 = gluNewQuadric()
        gluCylinder(quad1, COIN_SIZE * 0.4, COIN_SIZE * 0.4, COIN_SIZE * 0.15, 12, 1)
        
        # Top face
        glTranslatef(0, 0, COIN_SIZE * 0.15)
        glColor3f(1.0, 0.9, 0.1)  # Bright golden yellow
        quad2 = gluNewQuadric()
        gluCylinder(quad2, 0, COIN_SIZE * 0.4, 0, 12, 1)
        
        # Bottom face
        glTranslatef(0, 0, -COIN_SIZE * 0.15)
        glColor3f(0.85, 0.65, 0.0)  # Darker gold shadow
        gluCylinder(quad2, COIN_SIZE * 0.4, 0, 0, 12, 1)
        glPopMatrix()
        
        # Decorative center 
        glColor3f(1.0, 0.95, 0.2)  # Bright golden center
        glPushMatrix()
        glTranslatef(0, 0, COIN_SIZE * 0.08)
        gluSphere(gluNewQuadric(), COIN_SIZE * 0.15, 8, 8)
        glPopMatrix()        
        # Golden glow effect 
        glColor3f(1.0, 0.9, 0.4) 
        gluSphere(gluNewQuadric(), COIN_SIZE * 0.6, 8, 8)
        
        glPopMatrix()

def check_key_pickup() -> None:
    global key_position, has_key, key_collected, keys_collected_level2, key_positions_level2
    global keys_collected_level3, key_positions_level3
    
    if current_level == 3:
        return
    
    elif current_level == 2:
        if not key_positions_level2:
            return
            
        px, py = player['pos']
        pickup_radius = KEY_SIZE * 2.0
        
        for i, key_pos in enumerate(key_positions_level2[:]): 
            dx = key_pos[0] - px
            dy = key_pos[1] - py
            horizontal_distance = math.sqrt(dx*dx + dy*dy)
            
            if horizontal_distance < pickup_radius:
                key_positions_level2.remove(key_pos)
                keys_collected_level2 += 1
                print(f"🔑 Key {keys_collected_level2}/{keys_needed_level2} collected!")
                
                if keys_collected_level2 >= keys_needed_level2:
                    has_key = True
                    print("🗝️ ALL KEYS COLLECTED! You can now access the exit door.")
                else:
                    remaining = keys_needed_level2 - keys_collected_level2
                    print(f"🔍 Find {remaining} more key(s) to unlock the exit!")
                break
    else:
        if key_position is None or key_collected:
            return
            
        px, py = player['pos']
        dx = key_position[0] - px
        dy = key_position[1] - py
        horizontal_distance = math.sqrt(dx*dx + dy*dy)
        pickup_radius = KEY_SIZE * 2.0
        
        if horizontal_distance < pickup_radius:
            has_key = True
            key_collected = True
            print("🔑 Key collected! You can now access the exit door.")

def draw_key() -> None:
    if current_level == 3:
        return
        
    elif current_level == 2:
        for i, key_pos in enumerate(key_positions_level2):
            glPushMatrix()
            glTranslatef(key_pos[0], key_pos[1], key_pos[2])            
            # Different rotation for each key for variety
            glRotatef(time.time() * 45 + (i * 90), 0, 0, 1)            
            # vinno chabir jonno vinno color
            if i == 0:
                glColor3f(1.0, 0.9, 0.0) 
            else:
                glColor3f(0.1, 0.9, 1.0)             
            draw_single_key()  
            glPopMatrix()
    else:
        # Level 1: Draw single key 
        if key_position is None or key_collected:
            return
            
        glPushMatrix()
        glTranslatef(key_position[0], key_position[1], key_position[2])
        glRotatef(time.time() * 45, 0, 0, 1)
        glColor3f(1.0, 0.9, 0.0) 
        draw_single_key() 
        glPopMatrix()

def draw_single_key() -> None:
    
    # Key bow (circular head) 
    glPushMatrix()
    glTranslatef(0, KEY_SIZE * 0.4, 0)
    
    # Outer circle of bow
    glBegin(GL_TRIANGLES)
    for i in range(16):
        angle1 = (i * 2 * 3.14159) / 16
        angle2 = ((i + 1) * 2 * 3.14159) / 16
        
        # Triangle from center to edge
        glVertex3f(0, 0, 0)  # Center
        glVertex3f(KEY_SIZE * 0.25 * math.cos(angle1), KEY_SIZE * 0.25 * math.sin(angle1), 0)
        glVertex3f(KEY_SIZE * 0.25 * math.cos(angle2), KEY_SIZE * 0.25 * math.sin(angle2), 0)
    glEnd()  
    # Inner hole 
    glColor3f(0.2, 0.2, 0.2)
    glBegin(GL_TRIANGLES)
    for i in range(16):
        angle1 = (i * 2 * 3.14159) / 16
        angle2 = ((i + 1) * 2 * 3.14159) / 16
        
        glVertex3f(0, 0, 0)  # Center
        glVertex3f(KEY_SIZE * 0.15 * math.cos(angle1), KEY_SIZE * 0.15 * math.sin(angle1), 0)
        glVertex3f(KEY_SIZE * 0.15 * math.cos(angle2), KEY_SIZE * 0.15 * math.sin(angle2), 0)
    glEnd()
    
    # Reset color
    if current_level != 2:
        glColor3f(1.0, 0.9, 0.0)
    
    glPopMatrix()
    
    # Key neck (
    glBegin(GL_TRIANGLES)
    neck_width = KEY_SIZE * 0.06
    neck_start_y = KEY_SIZE * 0.15
    neck_end_y = KEY_SIZE * 0.05
    
    # Two triangles to make rectangle
    glVertex3f(-neck_width, neck_start_y, 0)
    glVertex3f(neck_width, neck_start_y, 0)
    glVertex3f(neck_width, neck_end_y, 0)
    
    glVertex3f(-neck_width, neck_start_y, 0)
    glVertex3f(neck_width, neck_end_y, 0)
    glVertex3f(-neck_width, neck_end_y, 0)
    glEnd()
    
    # Key blade main body (flat rectangle)
    glBegin(GL_TRIANGLES)
    blade_width = KEY_SIZE * 0.12
    blade_start_y = KEY_SIZE * 0.05
    blade_end_y = -KEY_SIZE * 0.35
    
    # Two triangles for main blade
    glVertex3f(-blade_width, blade_start_y, 0)
    glVertex3f(blade_width, blade_start_y, 0)
    glVertex3f(blade_width, blade_end_y, 0)
    
    glVertex3f(-blade_width, blade_start_y, 0)
    glVertex3f(blade_width, blade_end_y, 0)
    glVertex3f(-blade_width, blade_end_y, 0)
    glEnd()
    
    # Key teeth 
    glColor3f(0.8, 0.6, 0.0)  # Darker for teeth
    
    # Tooth 1 
    glBegin(GL_TRIANGLES)
    tooth1_x = blade_width
    tooth1_width = KEY_SIZE * 0.08
    tooth1_start_y = KEY_SIZE * 0.02
    tooth1_end_y = -KEY_SIZE * 0.06
    
    glVertex3f(tooth1_x, tooth1_start_y, 0)
    glVertex3f(tooth1_x + tooth1_width, tooth1_start_y, 0)
    glVertex3f(tooth1_x + tooth1_width, tooth1_end_y, 0)
    
    glVertex3f(tooth1_x, tooth1_start_y, 0)
    glVertex3f(tooth1_x + tooth1_width, tooth1_end_y, 0)
    glVertex3f(tooth1_x, tooth1_end_y, 0)
    glEnd()
    
    # Tooth 2 
    glBegin(GL_TRIANGLES)
    tooth2_width = KEY_SIZE * 0.06
    tooth2_start_y = -KEY_SIZE * 0.1
    tooth2_end_y = -KEY_SIZE * 0.16
    
    glVertex3f(tooth1_x, tooth2_start_y, 0)
    glVertex3f(tooth1_x + tooth2_width, tooth2_start_y, 0)
    glVertex3f(tooth1_x + tooth2_width, tooth2_end_y, 0)
    
    glVertex3f(tooth1_x, tooth2_start_y, 0)
    glVertex3f(tooth1_x + tooth2_width, tooth2_end_y, 0)
    glVertex3f(tooth1_x, tooth2_end_y, 0)
    glEnd()
    
    # Tooth 3 (small cut)
    glBegin(GL_TRIANGLES)
    tooth3_width = KEY_SIZE * 0.04
    tooth3_start_y = -KEY_SIZE * 0.2
    tooth3_end_y = -KEY_SIZE * 0.24
    
    glVertex3f(tooth1_x, tooth3_start_y, 0)
    glVertex3f(tooth1_x + tooth3_width, tooth3_start_y, 0)
    glVertex3f(tooth1_x + tooth3_width, tooth3_end_y, 0)
    
    glVertex3f(tooth1_x, tooth3_start_y, 0)
    glVertex3f(tooth1_x + tooth3_width, tooth3_end_y, 0)
    glVertex3f(tooth1_x, tooth3_end_y, 0)
    glEnd()
    
    # Reset to main color
    if current_level != 2:
        glColor3f(1.0, 0.9, 0.0)
    
    # Key tip 
    glBegin(GL_TRIANGLES)
    tip_center_y = -KEY_SIZE * 0.35
    tip_radius = KEY_SIZE * 0.12
    
    # Create semicircle for tip
    for i in range(8):
        angle1 = 3.14159 + (i * 3.14159) / 8  # Bottom half circle
        angle2 = 3.14159 + ((i + 1) * 3.14159) / 8
        
        glVertex3f(0, tip_center_y, 0)  # Center
        glVertex3f(tip_radius * math.cos(angle1), tip_center_y + tip_radius * math.sin(angle1), 0)
        glVertex3f(tip_radius * math.cos(angle2), tip_center_y + tip_radius * math.sin(angle2), 0)
    glEnd()

def check_exit_access() -> bool:
    global has_key
    
    # Player exit door er kache ase kina check koro
    px, py = player['pos']
    ex, ey = exit_cell[0] * CELL + CELL * 0.5, exit_cell[1] * CELL + CELL * 0.5
    
    distance = math.sqrt((px - ex)**2 + (py - ey)**2)
    
    if distance < CELL * 1.5:  # Exit door er kache
        if not has_key:
            print("🚪 Exit door locked! Age key ta find koro.")
            return False
        else:
            return True      
    return False 

def update_enemies(dt: float) -> None:
    global enemies
    for enemy in enemies[:]:  # Safe iteration jonno copy list
        # Simple AI: player er dike move kore
        px, py = player['pos']
        ex, ey = enemy['pos'][0], enemy['pos'][1]
        
        # Player er dike direction calculate kore
        dx = px - ex
        dy = py - ey
        distance = math.hypot(dx, dy)
        
        if distance > 1.0:  # Zero division avoid
            enemy['angle'] = math.degrees(math.atan2(dy, dx)) - 90.0
            
            # Normalize direction ar move toward player
            dx_norm = dx / distance
            dy_norm = dy / distance
            
            # New position calculate kore
            new_x = enemy['pos'][0] + dx_norm * enemy['speed'] * dt
            new_y = enemy['pos'][1] + dy_norm * enemy['speed'] * dt
            
            # Collision detect considering enemy radius
            enemy_radius = ENEMY_SIZE * 0.5  # Half size as radius
            
            # enemy size consider kore
            if is_position_valid_for_enemy(new_x, new_y, enemy_radius):
                enemy['pos'][0] = new_x
                enemy['pos'][1] = new_y
            else:
                # Direct move possible na, obstacle around move try kore
                test_x = enemy['pos'][0] + dx_norm * enemy['speed'] * dt
                if is_position_valid_for_enemy(test_x, enemy['pos'][1], enemy_radius):
                    enemy['pos'][0] = test_x
                else:
                    test_y = enemy['pos'][1] + dy_norm * enemy['speed'] * dt
                    if is_position_valid_for_enemy(enemy['pos'][0], test_y, enemy_radius):
                        enemy['pos'][1] = test_y

def is_position_valid_for_enemy(x: float, y: float, radius: float) -> bool:
    # Enemy circumference er multiple points check kore
    for angle in [0, 45, 90, 135, 180, 225, 270, 315]:  # 8 point
        check_x = x + radius * math.cos(math.radians(angle))
        check_y = y + radius * math.sin(math.radians(angle))
        
        # Maze coordinates e convert kore
        cx = int(check_x // CELL)
        cy = int(check_y // CELL)        
        # wall e ase kina check kore
        if not (0 <= cx < MAZE_W and 0 <= cy < MAZE_H) or maze[cy][cx] == 1:
            return False    
    # Center point check kore
    center_cx = int(x // CELL)
    center_cy = int(y // CELL)
    if not (0 <= center_cx < MAZE_W and 0 <= center_cy < MAZE_H) or maze[center_cy][center_cx] == 1:
        return False    
    return True

def check_bullet_enemy_collisions() -> None:
    global bullets, enemies, score
    for bullet in bullets[:]:
        for enemy in enemies[:]:
            # Distance calculate koro
            dx = bullet['pos'][0] - enemy['pos'][0]
            dy = bullet['pos'][1] - enemy['pos'][1]
            dz = bullet['pos'][2] - enemy['pos'][2]
            
            # XY plane horizontal distance
            horizontal_distance = math.sqrt(dx*dx + dy*dy)
            
            # Large monster er jonno generous collision
            collision_radius = ENEMY_SIZE * 1.5
            min_z = 0  # Ground
            max_z = ENEMY_SIZE * 2.0  # Full monster height
            
            if (horizontal_distance < collision_radius and 
                min_z <= bullet['pos'][2] <= max_z):
                # Collision detected - enemy damage
                try:
                    if enemy in enemies and bullet in bullets:
                        bullets.remove(bullet)                          
                        enemy['health'] -= 1  
                        
                        if enemy['health'] <= 0:
                            # Enemy destroyed
                            enemies.remove(enemy)
                            global enemies_killed
                            enemies_killed += 1
                            check_player_levelup()  # Level up check
                            score += 1
                            # print(f"Monster destroyed! Score: {score}, Enemies killed: {enemies_killed}")  # Debug print - DISABLED
                        else:
                            # print(f"Monster hit! Health: {enemy['health']}/{enemy['max_health']}")  # Debug print - DISABLED
                            pass
                        break  
                except ValueError:
                    pass  

def check_bullet_dragon_collisions() -> None:
    global bullets, dragon_boss, score, game_won
    
    if not dragon_boss:
        return 
    
    for bullet in bullets[:]:
        # Bullet ar dragon er distance
        dx = bullet['pos'][0] - dragon_boss['pos'][0]
        dy = bullet['pos'][1] - dragon_boss['pos'][1]
        dz = bullet['pos'][2] - dragon_boss['pos'][2]
        
        horizontal_distance = math.sqrt(dx*dx + dy*dy)
        
        collision_radius = 100.0
        min_z = -50.0
        max_z = 100.0
        
        if (horizontal_distance < collision_radius and 
            min_z <= bullet['pos'][2] <= max_z):
            # Collision detected
            # print("🎯 BULLET HIT DRAGON!")  # Debug print - DISABLED
            try:
                if bullet in bullets:
                    bullets.remove(bullet)
                    
                    if not dragon_awake:
                        # Dragon sleeping - bullet bounce off
                        print("💤 Sleeping dragon er scales bullet deflect kore! Age wake koro!")
                    else:
                        # Dragon awake - damage
                        dragon_boss['health'] -= 1
                        score += 50  # Bonus
                        
                        # print(f"🎯 Dragon hit! Health: {dragon_boss['health']}/{dragon_boss['max_health']}")  # Debug print - DISABLED
                        
                        if dragon_boss['health'] <= 0:
                            print("🏆 DRAGON DEFEATED! Treasure tomar!")
                            print("🚪 Exit portal open! Escape koro!")
                            score += 1000
                            
                            if dragon_boss in enemies:
                                enemies.remove(dragon_boss)
                            dragon_boss = None
                            
                            game_won = True
                            # print(f"🔍 DEBUG: game_won True! Current level: {current_level}")  # Debug print - DISABLED
                            
                            # print("🔍 DEBUG: check_win_lose() call immediately...")  # Debug print - DISABLED
                            check_win_lose()
                        
            except (ValueError, RuntimeError):
                pass
            break 

def create_dragon_ball(dragon, target) -> None:
    global dragon_balls    
    # Calculate direction from dragon to player
    dx = target['pos'][0] - dragon['pos'][0]
    dy = target['pos'][1] - dragon['pos'][1]    
    # Handle player z-coordinate
    player_z = target['pos'][2] if len(target['pos']) > 2 else 30.0  # Default player height
    dz = player_z - dragon['pos'][2]    
    # Normalize direction
    length = math.sqrt(dx*dx + dy*dy + dz*dz)
    if length > 0:
        dx /= length
        dy /= length
        dz /= length    
    # Create dragon ball projectile
    dragon_ball = {
        'pos': [dragon['pos'][0], dragon['pos'][1], dragon['pos'][2] + 20],  # Start above dragon
        'dir': [dx, dy, dz],  # Direction toward player
        'speed': 300.0,  # Dragon ball speed
        'lifetime': 5.0,  # 5 seconds to reach player
        'damage': 30  
    }
    
    dragon_balls.append(dragon_ball)
    # Dragon ball launch debug messages - DISABLED for cleaner output
    # print("=" * 60)
    # print(f"🐲 DRAGON BALL LAUNCHED!")
    # print(f"📍 Position: ({dragon_ball['pos'][0]:.1f}, {dragon_ball['pos'][1]:.1f}, {dragon_ball['pos'][2]:.1f})")
    # print(f"🎯 Target Direction: ({dx:.2f}, {dy:.2f}, {dz:.2f})")
    # print(f"💨 Speed: {dragon_ball['speed']} units/sec")
    # print(f"⏱️ Lifetime: {dragon_ball['lifetime']} seconds")
    # print(f"💀 Damage: {dragon_ball['damage']} HP")
    # print(f"🔢 Total Dragon Balls Active: {len(dragon_balls)}")
    # print("=" * 60)

def update_dragon_balls(dt: float) -> None:
    global dragon_balls
    
    for ball in dragon_balls[:]: 
        ball['pos'][0] += ball['dir'][0] * ball['speed'] * dt
        ball['pos'][1] += ball['dir'][1] * ball['speed'] * dt
        ball['pos'][2] += ball['dir'][2] * ball['speed'] * dt        
        # Reduce lifetime
        ball['lifetime'] -= dt        
        # Remove expired dragon balls
        if ball['lifetime'] <= 0:
            dragon_balls.remove(ball)
            # print("💨 Dragon ball dissipated harmlessly (expired)")  # Debug print - DISABLED
            # print(f"🔢 Remaining Dragon Balls: {len(dragon_balls)}")  # Debug print - DISABLED


def check_dragon_ball_collisions() -> None:
    global dragon_balls, player, cheat_view
    
    if cheat_view:  # Player is invincible in cheat mode
        return
    
    for ball in dragon_balls[:]:
        # Calculate distance to player
        dx = ball['pos'][0] - player['pos'][0]
        dy = ball['pos'][1] - player['pos'][1]
        
        player_z = player['pos'][2] if len(player['pos']) > 2 else 30.0  # Default player height
        dz = ball['pos'][2] - player_z
        
        distance = math.sqrt(dx*dx + dy*dy + dz*dz)
        
        hit_radius = 30.0  
        
        if distance < hit_radius:
            dragon_balls.remove(ball)
            player['health'] -= ball['damage']
            # Dragon ball impact messages - DISABLED for cleaner output
            # print("=" * 50)
            # print("💥💥 DRAGON BALL IMPACT! 💥💥")
            # print(f"🔥 The blazing dragon ball explodes on contact!")
            # print(f"💀 You take {ball['damage']} fire damage!")
            # print(f"❤️ Health: {player['health']}/100")
            # print("=" * 50)
            
            if player['health'] <= 0:
                global game_over
                game_over = True
                print("💀 You were overwhelmed by the dragon's power!")
                print("🔥 The dragon's fire has consumed you!")

def draw_dragon_balls() -> None:
    global dragon_balls
    
    for ball in dragon_balls:
        glPushMatrix()
        glTranslatef(ball['pos'][0], ball['pos'][1], ball['pos'][2])

        import time
        pulse = 0.2 * math.sin(time.time() * 10)  # Fast pulsing
        size = 12.0 + pulse  
        
        # Outer glow effect 
        glColor4f(1.0, 0.2, 0.0, 0.3) 
        quadric = gluNewQuadric()
        gluSphere(quadric, size + 4.0, 12, 12)  
        gluDeleteQuadric(quadric)
        
        # Main dragon ball 
        glColor3f(1.0, 0.4, 0.0)  
        quadric = gluNewQuadric()
        gluSphere(quadric, size, 16, 16)  
        gluDeleteQuadric(quadric)
        
        # Inner core 
        glColor3f(1.0, 1.0, 0.5)  
        quadric = gluNewQuadric()
        gluSphere(quadric, size * 0.5, 12, 12) 
        gluDeleteQuadric(quadric)
        
        glPopMatrix()


def check_enemy_player_collisions() -> None:
    global enemies, player
    
    if cheat_view:
        return
    
    for enemy in enemies[:]:
        # Enemy ar player er distance calculate kore
        px, py = player['pos']
        player_height = 30.0  # Player center height 
        
        dx = enemy['pos'][0] - px
        dy = enemy['pos'][1] - py
        dz = enemy['pos'][2] - player_height
        
        # Horizontal distance
        horizontal_distance = math.sqrt(dx*dx + dy*dy)
        
        # Generous collision parameters
        collision_radius = ENEMY_SIZE * 1.5  
        height_tolerance = ENEMY_SIZE * 2.0  
        
        if (horizontal_distance < collision_radius and 
            abs(dz) < height_tolerance):
            # Enemy player hit
            try:
                if enemy in enemies:
                    enemies.remove(enemy)
                player['health'] -= 10  # 10 health komao
                # print(f"COLLISION DETECTED! Player hit! Health: {player['health']}")  # Debug print - DISABLED
                
                # Player dead kina check kore
                if player['health'] <= 0:
                    global game_over
                    game_over = True
                    # print("Game Over! Player health 0")  # Debug print - DISABLED
                    
            except ValueError:
                pass

def check_health_kit_pickups() -> None:
    global health_kits, player
    for kit in health_kits[:]:
        # Health kit ar player er distance calculate kore
        px, py = player['pos']
        
        dx = kit['pos'][0] - px
        dy = kit['pos'][1] - py
        
        # Horizontal distance for pickup
        horizontal_distance = math.sqrt(dx*dx + dy*dy)
        
        # Pickup range - easy collection er jonno generous
        pickup_radius = HEALTH_KIT_SIZE * 3.0  # Easy pick up
        
        if horizontal_distance < pickup_radius:
            # Player health full na thakle pickup allow koro
            if player['health'] < max_health:
                # heal kore ar kit remove koro
                try:
                    if kit in health_kits:
                        health_kits.remove(kit)
                    old_health = player['health']
                    player['health'] = min(max_health, player['health'] + HEALTH_KIT_HEAL)
                    health_gained = player['health'] - old_health
                    # print(f"Health kit pick up! +{health_gained} HP. Health: {player['health']}/{max_health}")  # Debug print - DISABLED
                        
                except ValueError:
                    pass
            else:
                # print(f"Health full! Health kit won't be picked up. (Health: {player['health']}/{max_health})")  # Debug print - DISABLED
                pass


def draw_enemies() -> None:
    if current_level == 3:
        # Level 3: Dragon boss special rendering
        draw_dragon_boss()
        return    
    # Level 1 & 2: Regular enemies draw kore
    for enemy in enemies:
        glPushMatrix()
        glTranslatef(enemy['pos'][0], enemy['pos'][1], enemy['pos'][2])
        
        # Enemy rotate koro jate player er dike face kore
        glRotatef(enemy['angle'], 0, 0, 1)  # Z-axis rotation
        
        # Legs draw kore
        glColor3f(0.1, 0.1, 0.1)  
        glPushMatrix()
        glTranslatef(-ENEMY_SIZE * 0.2, 0, -ENEMY_SIZE * 0.4)  #left leg
        glScalef(0.3, 0.3, 0.8)
        glutSolidCube(ENEMY_SIZE * 0.6)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(ENEMY_SIZE * 0.2, 0, -ENEMY_SIZE * 0.4)  # Right leg
        glScalef(0.3, 0.3, 0.8)
        glutSolidCube(ENEMY_SIZE * 0.6)
        glPopMatrix()
        
        # Torso draw kore 
        glColor3f(0.15, 0.15, 0.15)  
        glPushMatrix()
        glTranslatef(0, 0, ENEMY_SIZE * 0.1)
        glScalef(0.8, 0.5, 1.0)
        glutSolidCube(ENEMY_SIZE * 0.7)
        glPopMatrix()
        
        # Head draw koro (red skin)
        glPushMatrix()
        glTranslatef(0, 0, ENEMY_SIZE * 0.6)
        glColor3f(0.8, 0.2, 0.2)  # Red skin
        gluSphere(gluNewQuadric(), ENEMY_SIZE * 0.35, 12, 12)
        glPopMatrix()
        
        # Glowing red eyes draw kore
        glPushMatrix()
        glTranslatef(-ENEMY_SIZE * 0.15, ENEMY_SIZE * 0.25, ENEMY_SIZE * 0.7)  # Left eye
        glColor3f(1.0, 0.0, 0.0)
        gluSphere(gluNewQuadric(), 3.0, 8, 8)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(ENEMY_SIZE * 0.15, ENEMY_SIZE * 0.25, ENEMY_SIZE * 0.7)  # Right eye
        glColor3f(1.0, 0.0, 0.0)
        gluSphere(gluNewQuadric(), 3.0, 8, 8)
        glPopMatrix()
        
        # Arms draw kore
        glColor3f(0.8, 0.2, 0.2)
        glPushMatrix()
        glTranslatef(-ENEMY_SIZE * 0.5, 0, ENEMY_SIZE * 0.2)  # Left arm
        glScalef(0.25, 0.25, 0.8)
        glutSolidCube(ENEMY_SIZE * 0.6)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(ENEMY_SIZE * 0.5, 0, ENEMY_SIZE * 0.2)  # Right arm
        glScalef(0.25, 0.25, 0.8)
        glutSolidCube(ENEMY_SIZE * 0.6)
        glPopMatrix()
        
        # Hands draw kore 
        glColor3f(0.7, 0.15, 0.15)
        glPushMatrix()
        glTranslatef(-ENEMY_SIZE * 0.5, 0, -ENEMY_SIZE * 0.1)  # Left hand
        gluSphere(gluNewQuadric(), ENEMY_SIZE * 0.15, 8, 8)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(ENEMY_SIZE * 0.5, 0, -ENEMY_SIZE * 0.1)  # Right hand
        gluSphere(gluNewQuadric(), ENEMY_SIZE * 0.15, 8, 8)
        glPopMatrix()
        
        glPopMatrix()

def draw_hazards() -> None:

    if current_level == 1:
        for spike in spike_traps:
            glPushMatrix()
            glTranslatef(spike['x'], spike['y'], spike['z'])
            
            if spike['state'] == 'hidden':
                # Draw subtle floor marking
                glColor3f(0.4, 0.4, 0.4)
                glPushMatrix()
                glTranslatef(0, 0, 0.1)
                glScalef(CELL * 0.6, CELL * 0.6, 0.1)
                glutSolidCube(1.0)
                glPopMatrix()
            
            elif spike['state'] == 'warning':
                # warning indicator
                warning_intensity = 0.5 + 0.5 * math.sin(time.time() * 10)
                glColor3f(warning_intensity, 0.1, 0.1)
                glPushMatrix()
                glTranslatef(0, 0, 0.1)
                glScalef(CELL * 0.8, CELL * 0.8, 0.2)
                glutSolidCube(1.0)
                glPopMatrix()
            
            elif spike['state'] == 'active':
                glColor3f(0.6, 0.6, 0.6)  
                
                for i in range(4):
                    glPushMatrix()
                    angle = (i * 90) * (3.14159 / 180)
                    offset_x = CELL * 0.2 * math.cos(angle)
                    offset_y = CELL * 0.2 * math.sin(angle)
                    glTranslatef(offset_x, offset_y, 0)
                    # Remove rotation to keep spikes vertical
                    gluCylinder(gluNewQuadric(), 2, 0.5, 16, 8, 1)
                    glPopMatrix()
                
                # base plate
                glColor3f(0.3, 0.3, 0.3)
                glPushMatrix()
                glTranslatef(0, 0, 0.5)
                glScalef(CELL * 0.6, CELL * 0.6, 1)
                glutSolidCube(1.0)
                glPopMatrix()
            
            elif spike['state'] == 'retracting':
                #  retracting spikes 
                retract_progress = 1.0 - (spike['active_timer'] / 0.5)
                spike_height = 16 * retract_progress
                
                glColor3f(0.6, 0.6, 0.6)
                for i in range(4):
                    glPushMatrix()
                    angle = (i * 90) * (3.14159 / 180)
                    offset_x = CELL * 0.2 * math.cos(angle)
                    offset_y = CELL * 0.2 * math.sin(angle)
                    glTranslatef(offset_x, offset_y, 0)
                    # Remove rotation to keep spikes vertical
                    gluCylinder(gluNewQuadric(), 2, 0.5, spike_height, 8, 1)
                    glPopMatrix()
            
            glPopMatrix()
    
    elif current_level == 2:
        for i, blade in enumerate(blade_traps):
            glPushMatrix()
            glTranslatef(blade['x'], blade['y'], blade['z'])
            
            # spinning blade
            rotation = time.time() * 360 * 2  # Slower
            glRotatef(rotation, 0, 0, 1)
            
            # large base platform 
            glColor3f(0.3, 0.3, 0.3)
            glPushMatrix()
            glTranslatef(0, 0, -12)
            glScalef(CELL * 0.8, CELL * 0.8, 2)
            glutSolidCube(1.0)
            glPopMatrix()
            
            # Blade color
            glColor3f(0.8, 0.1, 0.1)
            
            # main blade disk 
            glPushMatrix()
            glRotatef(90, 1, 0, 0)
            gluCylinder(gluNewQuadric(), 18, 18, 4, 16, 1)  
            glPopMatrix()
            
            # blade cuts
            glColor3f(0.1, 0.1, 0.1)
            for j in range(8):
                glPushMatrix()
                glRotatef(j * 45, 0, 0, 1)
                glTranslatef(12, 0, 0)
                glScalef(12, 3, 5)
                glutSolidCube(1.0)
                glPopMatrix()
            
            # center hub
            glColor3f(0.2, 0.2, 0.2)
            gluSphere(gluNewQuadric(), 6, 12, 12)
            
            # warning glow
            glColor3f(1.0, 0.4, 0.0)
            glPushMatrix()
            glScalef(1.8, 1.8, 0.8)
            gluSphere(gluNewQuadric(), 22, 16, 12)
            glPopMatrix()
            
            glPopMatrix()


def init_level3_arena() -> None: #drogon: level 3 function
    global treasure_piles, dragon_awake, dragon_breath_cooldown, dragon_boss, dragon_balls
    global keys_collected_level3
    
    treasure_piles = []
    dragon_awake = False
    dragon_boss = None
    dragon_breath_cooldown = 0
    dragon_balls = []  # Clear any existing dragon balls
    keys_collected_level3 = 0
    
    # Generate treasure pile positions for cover
    arena_size = level3_arena_size
    center = arena_size // 2
    
    # Place treasure piles randomly but not too close to dragon
    for i in range(level3_treasure_count):
        while True:
            x = random.randint(5, arena_size - 5)
            y = random.randint(5, arena_size - 5)
            
            # Don't place too close to dragon's position
            distance_from_center = math.sqrt((x - center)**2 + (y - center)**2)
            if distance_from_center > 8 and distance_from_center < arena_size * 0.4:
                treasure_piles.append([x * CELL, y * CELL, 0])
                break

def spawn_dragon_boss() -> None:
    global enemies, dragon_boss
    
    arena_size = level3_arena_size
    center_x = (arena_size // 2) * CELL
    center_y = (arena_size // 2) * CELL
    
    enemies.clear()
    
    dragon_boss = {
        'pos': [center_x, center_y, level3_dragon_size * ENEMY_SIZE * 1.0],  
        'health': level3_dragon_health,
        'max_health': level3_dragon_health,
        'speed': ENEMY_SPEED * 0.3,  
        'angle': 0.0,
        'is_dragon': True,  
        'size_multiplier': level3_dragon_size
    }
    enemies.append(dragon_boss) 
    
    # print(f"🐉 Dragon Boss spawned at arena center ({center_x:.1f}, {center_y:.1f}) with {level3_dragon_health} HP")  # Debug print - DISABLED
    # print(f"🛡️ Dragon starts SLEEPING - collect all keys to awaken it!")  # Debug print - DISABLED
    # print(f"🔍 Debug: Dragon position: {dragon_boss['pos']}, Health: {dragon_boss['health']}")  # Debug print - DISABLED

def wake_dragon_proximity() -> None:
    global dragon_awake
    if not dragon_awake and dragon_boss:
        # distance between player and dragon
        dx = player['pos'][0] - dragon_boss['pos'][0]
        dy = player['pos'][1] - dragon_boss['pos'][1]
        distance = math.sqrt(dx*dx + dy*dy)
        
        # Dragon wakes up when player gets within 200 units
        wake_distance = 200.0
        if distance < wake_distance:
            dragon_awake = True
            print("=" * 50)
            print("🐉 THE DRAGON AWAKENS! 🐉")
            print("🔥 You've disturbed its slumber! The massive beast rises!")
            print("👁️ Its glowing eyes lock onto you with fury!")
            print("⚔️ PREPARE FOR BATTLE!")
            # print("🔍 Debug: Dragon awake status set to True!")  # Debug print - DISABLED
            print("=" * 50)

def update_dragon_ai() -> None:
    global dragon_breath_cooldown, cheat_view
    
    # current time
    current_time = time.time()
    
    for enemy in enemies:
        if enemy.get('is_dragon', False):
            dragon_pos = enemy['pos']
            player_pos = player['pos']
            
            # Calculate distance to player
            dx = player_pos[0] - dragon_pos[0]
            dy = player_pos[1] - dragon_pos[1]
            distance = math.sqrt(dx*dx + dy*dy)
            
            # If dragon is sleeping and player gets close, give warning
            if not dragon_awake and distance < 200:
                if not hasattr(enemy, 'last_warning_time'):
                    enemy['last_warning_time'] = 0
                
                if current_time - enemy['last_warning_time'] > 3:  # Warning every 3 seconds
                    # print("😴 The massive dragon sleeps peacefully... its treasure scattered around...")  # Debug print - DISABLED
                    # print("🔑 Collect all keys quietly to avoid waking the beast!")  # Debug print - DISABLED
                    enemy['last_warning_time'] = current_time
            
            if dragon_awake:
                if dragon_breath_cooldown > 0:
                    dragon_breath_cooldown -= 1
                
                if dragon_breath_cooldown <= 0:
                    if distance < 500: 
                        # Create dragon ball projectile
                        create_dragon_ball(enemy, player)
                        dragon_breath_cooldown = 120  
                        # Show appropriate message based on cheat mode
                        if cheat_view:
                            # print(f"🔥 Dragon hurls a blazing dragon ball at you! (CHEAT: Invincible)")  # Debug print - DISABLED
                            pass
                        else:
                            print(f"🔥 Dragon hurls a blazing dragon ball at you! DODGE!")

                if distance < 200:
                        if current_time - enemy.get('last_roar_time', 0) > 3:  # Roar every 3 seconds
                            # print("🐉 ROOOOAAR! The dragon is enraged by your presence!")  # Debug print - DISABLED
                            # print("⚔️ Fight back! Shoot the dragon to defeat it!")  # Debug print - DISABLED
                            enemy['last_roar_time'] = current_time

def draw_level3_arena() -> None:
    arena_size = level3_arena_size
    
    # Arena floor draw kore
    glColor3f(0.3, 0.3, 0.3)
    glBegin(GL_QUADS)
    glVertex3f(0, 0, -10)
    glVertex3f(arena_size * CELL, 0, -10)
    glVertex3f(arena_size * CELL, arena_size * CELL, -10)
    glVertex3f(0, arena_size * CELL, -10)
    glEnd()
    
    # Arena wall draw kore
    wall_height = 100
    glColor3f(0.4, 0.2, 0.1)  # Dark brown stone
    
    # North wall
    glBegin(GL_QUADS)
    glVertex3f(0, 0, -10)
    glVertex3f(arena_size * CELL, 0, -10)
    glVertex3f(arena_size * CELL, 0, wall_height)
    glVertex3f(0, 0, wall_height)
    glEnd()
    
    # South wall
    glBegin(GL_QUADS)
    glVertex3f(0, arena_size * CELL, -10)
    glVertex3f(arena_size * CELL, arena_size * CELL, -10)
    glVertex3f(arena_size * CELL, arena_size * CELL, wall_height)
    glVertex3f(0, arena_size * CELL, wall_height)
    glEnd()
    
    # East wall
    glBegin(GL_QUADS)
    glVertex3f(arena_size * CELL, 0, -10)
    glVertex3f(arena_size * CELL, arena_size * CELL, -10)
    glVertex3f(arena_size * CELL, arena_size * CELL, wall_height)
    glVertex3f(arena_size * CELL, 0, wall_height)
    glEnd()
    
    # West wall
    glBegin(GL_QUADS)
    glVertex3f(0, 0, -10)
    glVertex3f(0, arena_size * CELL, -10)
    glVertex3f(0, arena_size * CELL, wall_height)
    glVertex3f(0, 0, wall_height)
    glEnd()

def draw_treasure_piles() -> None:
    for pile in treasure_piles:
        x, y, z = pile
        
        # Golden treasure pile
        glColor3f(1.0, 0.8, 0.0) 
        
        glPushMatrix()
        glTranslatef(x, y, z + CELL * 0.3)
        
        # pile as stacked cubes
        for i in range(3):
            glPushMatrix()
            glTranslatef(0, 0, i * CELL * 0.2)
            glScalef(CELL * 0.8, CELL * 0.8, CELL * 0.4)
            glutSolidCube(1.0)
            glPopMatrix()
        
        glPopMatrix()

def draw_dragon_boss() -> None:
    for enemy in enemies:
        if enemy.get('is_dragon', False):
            x, y, z = enemy['pos']
            size_mult = enemy.get('size_multiplier', 1.0)
            
            # Dragon color 
            if dragon_awake:
                glColor3f(0.8, 0.1, 0.1)  
            else:
                glColor3f(0.5, 0.3, 0.2) 
            
            glPushMatrix()
            glTranslatef(x, y, z)
            
            dragon_size = ENEMY_SIZE * size_mult
            
            # Dragon body 
            glPushMatrix()
            glScalef(dragon_size * 1.5, dragon_size * 2.0, dragon_size * 1.0)
            glutSolidCube(1.0)
            glPopMatrix()
            
            # Dragon head 
            glColor3f(0.7, 0.2, 0.1)  # Slightly different shade for head
            glPushMatrix()
            glTranslatef(dragon_size * 1.0, 0, dragon_size * 0.5)
            glScalef(dragon_size * 0.8, dragon_size * 0.8, dragon_size * 0.8)
            glutSolidCube(1.0)
            glPopMatrix()
            
            # Dragon eyes 
            glColor3f(1.0, 0.8, 0.0)  
            # Left eye
            glPushMatrix()
            glTranslatef(dragon_size * 1.2, -dragon_size * 0.2, dragon_size * 0.7)
            glScalef(dragon_size * 0.1, dragon_size * 0.1, dragon_size * 0.1)
            glutSolidCube(1.0)
            glPopMatrix()
            
            # Right eye
            glPushMatrix()
            glTranslatef(dragon_size * 1.2, dragon_size * 0.2, dragon_size * 0.7)
            glScalef(dragon_size * 0.1, dragon_size * 0.1, dragon_size * 0.1)
            glutSolidCube(1.0)
            glPopMatrix()
            
            # Dragon tail
            glColor3f(0.6, 0.2, 0.1)
            glPushMatrix()
            glTranslatef(-dragon_size * 1.2, 0, dragon_size * 0.2)
            glScalef(dragon_size * 0.5, dragon_size * 0.5, dragon_size * 1.5)
            glutSolidCube(1.0)
            glPopMatrix()
            
            # Dragon wings 
            if dragon_awake:
                glColor3f(0.4, 0.1, 0.1)  
            else:
                glColor3f(0.3, 0.2, 0.1)  
            
            # Left wing
            glPushMatrix()
            if dragon_awake:
                glTranslatef(-dragon_size * 1.0, -dragon_size * 0.8, dragon_size * 0.8)
                glRotatef(30, 0, 0, 1)
            else:
                glTranslatef(-dragon_size * 0.5, -dragon_size * 0.3, dragon_size * 0.5)
                glRotatef(10, 0, 0, 1)
            glScalef(dragon_size * 1.5, dragon_size * 0.3, dragon_size * 1.0)
            glutSolidCube(1.0)
            glPopMatrix()
            
            # Right wing
            glPushMatrix()
            if dragon_awake:
                glTranslatef(-dragon_size * 1.0, dragon_size * 0.8, dragon_size * 0.8)
                glRotatef(-30, 0, 0, 1)
            else:
                glTranslatef(-dragon_size * 0.5, dragon_size * 0.3, dragon_size * 0.5)
                glRotatef(-10, 0, 0, 1)
            glScalef(dragon_size * 1.5, dragon_size * 0.3, dragon_size * 1.0)
            glutSolidCube(1.0)
            glPopMatrix()
            
            glPopMatrix()
            
            # fire breath effect 
            if dragon_awake and dragon_breath_cooldown > 60:  # Show fire for first half of cooldown
                draw_fire_breath_effect(x, y, z, dragon_size)

def draw_fire_breath_effect(dragon_x, dragon_y, dragon_z, dragon_size):
    glColor3f(1.0, 0.4, 0.0)

    for i in range(10):
        glPushMatrix()
        # Fire extends in front of dragon
        fire_x = dragon_x + dragon_size + i * 20
        fire_y = dragon_y + random.uniform(-30, 30)
        fire_z = dragon_z + random.uniform(0, 50)
        
        glTranslatef(fire_x, fire_y, fire_z)
        glScalef(10, 10, 10)
        glutSolidCube(1.0)
        glPopMatrix()

def check_level3_collision() -> bool:
    px, py = player['pos']
    arena_size = level3_arena_size * CELL
    
    # arena boundaries
    if px < CELL or px > arena_size - CELL or py < CELL or py > arena_size - CELL:
        return True
    
    # Check collision with treasure piles
    player_radius = 15
    for pile in treasure_piles:
        pile_x, pile_y = pile[0], pile[1]
        distance = math.sqrt((px - pile_x)**2 + (py - pile_y)**2)
        if distance < CELL * 0.6 + player_radius:
            return True
    
    return False

def draw_health_kits() -> None:
    for kit in health_kits:
        glPushMatrix()
        glTranslatef(kit['pos'][0], kit['pos'][1], kit['pos'][2])
        
        glRotatef(time.time() * 30, 0, 0, 1)  # Slow rotation on Z-axis

        glColor3f(0.9, 0.9, 0.9) 
        glPushMatrix()
        glTranslatef(0, 0, -HEALTH_KIT_SIZE * 0.4) 
        glScalef(1.8, 1.8, 0.1)  # Flat platform
        glutSolidCube(HEALTH_KIT_SIZE * 0.3)
        glPopMatrix()
        
        # Draw the red cross LAST 
        glColor3f(1.0, 0.0, 0.0)  
        
        # Vertical bar of the cross 
        glPushMatrix()
        glScalef(0.25, 0.25, 1.5)  
        glutSolidCube(HEALTH_KIT_SIZE * 0.6)
        glPopMatrix()
        
        # Horizontal bar of the cross 
        glPushMatrix()
        glScalef(1.5, 0.25, 0.25)  
        glutSolidCube(HEALTH_KIT_SIZE * 0.6)
        glPopMatrix()

        glColor3f(0.8, 0.0, 0.0) 
        
        # Top sphere
        glPushMatrix()
        glTranslatef(0, 0, HEALTH_KIT_SIZE * 0.45)
        gluSphere(gluNewQuadric(), HEALTH_KIT_SIZE * 0.08, 8, 8)
        glPopMatrix()
        
        # Bottom sphere
        glPushMatrix()
        glTranslatef(0, 0, -HEALTH_KIT_SIZE * 0.45)
        gluSphere(gluNewQuadric(), HEALTH_KIT_SIZE * 0.08, 8, 8)
        glPopMatrix()
        
        # Left sphere
        glPushMatrix()
        glTranslatef(-HEALTH_KIT_SIZE * 0.45, 0, 0)
        gluSphere(gluNewQuadric(), HEALTH_KIT_SIZE * 0.08, 8, 8)
        glPopMatrix()
        
        # Right sphere
        glPushMatrix()
        glTranslatef(HEALTH_KIT_SIZE * 0.45, 0, 0)
        gluSphere(gluNewQuadric(), HEALTH_KIT_SIZE * 0.08, 8, 8)
        glPopMatrix()
        
        glPopMatrix()

def draw_minimap() -> None:
    if not show_minimap:
        return
    
    # Hide minimap in Level 3
    if current_level == 3:
        return
        
    glDisable(GL_DEPTH_TEST)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix(); glLoadIdentity(); gluOrtho2D(0, WIN_W, 0, WIN_H)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix(); glLoadIdentity()

    x0, y0 = WIN_W-260, WIN_H-260
    size = 240
    # Use appropriate maze size based on current level
    maze_size = level2_maze_size if current_level == 2 else MAZE_W
    cell = size/maze_size
    # background
    glColor3f(0.05,0.05,0.05)
    glBegin(GL_QUADS)
    glVertex2f(x0, y0)
    glVertex2f(x0+size, y0)
    glVertex2f(x0+size, y0+size)
    glVertex2f(x0, y0+size)
    glEnd()
    # maze cells
    for cy in range(MAZE_H):
        for cx in range(MAZE_W):
            if maze[cy][cx] == 1 and not cheat_view:
                glColor3f(0.35,0.35,0.35)
            else:
                glColor3f(0.12,0.12,0.12)
            x1 = x0 + cx*cell
            y1 = y0 + cy*cell
            glBegin(GL_QUADS)
            glVertex2f(x1, y1)
            glVertex2f(x1+cell, y1)
            glVertex2f(x1+cell, y1+cell)
            glVertex2f(x1, y1+cell)
            glEnd()
    # player
    glColor3f(1,0,0)
    px = x0 + (player['pos'][0]/CELL)*cell
    py = y0 + (player['pos'][1]/CELL)*cell
    glPointSize(6); glBegin(GL_POINTS); glVertex2f(px, py); glEnd()
    # exit
    glColor3f(1,1,0)
    ex = x0 + exit_cell[0]*cell
    ey = y0 + exit_cell[1]*cell
    glPointSize(6); glBegin(GL_POINTS); glVertex2f(ex, ey); glEnd()
    
    # key(s) display based on level
    if current_level == 2:
        # Level 2: Multiple keys system
        for i, key_pos in enumerate(key_positions_level2):
            if i == 0:
                glColor3f(1.0, 0.8, 0.0) 
            else:
                glColor3f(0.0, 0.8, 1.0) 
            kx = x0 + (key_pos[0]/CELL)*cell
            ky = y0 + (key_pos[1]/CELL)*cell
            glPointSize(8); glBegin(GL_POINTS); glVertex2f(kx, ky); glEnd()
    else:
        # Level 1: Single key system
        if key_position is not None and not key_collected:
            glColor3f(1.0, 0.8, 0.0)  # Golden color for key
            kx = x0 + (key_position[0]/CELL)*cell
            ky = y0 + (key_position[1]/CELL)*cell
            glPointSize(8); glBegin(GL_POINTS); glVertex2f(kx, ky); glEnd()
    
    # coins
    glColor3f(1.0, 0.9, 0.2) 
    for coin in coins:
        if 'x' in coin:
            cx_map = x0 + (coin['x']/CELL)*cell
            cy_map = y0 + (coin['y']/CELL)*cell
        elif 'pos' in coin:
            cx_map = x0 + (coin['pos'][0]/CELL)*cell
            cy_map = y0 + (coin['pos'][1]/CELL)*cell
        else:
            continue  
        glPointSize(4); glBegin(GL_POINTS); glVertex2f(cx_map, cy_map); glEnd()

    glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)
    glEnable(GL_DEPTH_TEST)

def draw_crosshair() -> None:
    glDisable(GL_DEPTH_TEST)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix(); glLoadIdentity(); gluOrtho2D(0, WIN_W, 0, WIN_H)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix(); glLoadIdentity()
    cx, cy = WIN_W//2, WIN_H//2
    sz = 8
    glColor3f(1,1,1)
    glBegin(GL_LINES)
    glVertex2f(cx-sz, cy); glVertex2f(cx+sz, cy)
    glVertex2f(cx, cy-sz); glVertex2f(cx, cy+sz)
    glEnd()
    glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)
    glEnable(GL_DEPTH_TEST)

def draw_hud_text() -> None:
    glDisable(GL_DEPTH_TEST)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix(); glLoadIdentity(); gluOrtho2D(0, WIN_W, 0, WIN_H)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix(); glLoadIdentity()
    glColor3f(1,1,1)
    # Health 
    health_text = f"HP: {player['health']}/{max_health}"
    draw_text(10, WIN_H-24, health_text)
    # Score
    score_text = f"Score: {score}"
    draw_text(10, WIN_H-48, score_text)
    # Level indicator
    glColor3f(0.0, 1.0, 1.0)  
    level_text = f"Level: {current_level}/{max_levels}"
    draw_text(10, WIN_H-72, level_text)
    glColor3f(1, 1, 1)  
    # Player level indicator
    glColor3f(0.0, 1.0, 0.0)  
    if player_level < max_player_level:
        required_kills = enemies_needed_for_levelup[player_level - 1]
        remaining_kills = required_kills - enemies_killed
        player_level_text = f"Player Lv.{player_level} ({remaining_kills} kills to Lv.{player_level + 1})"
    else:
        player_level_text = f"Player Lv.{player_level} (MAX LEVEL)"
    draw_text(10, WIN_H-96, player_level_text)
    glColor3f(1, 1, 1)  # Reset to white
    # Coins
    coins_needed = COINS_FOR_UPGRADE - (coins_collected % COINS_FOR_UPGRADE)
    glColor3f(1.0, 0.9, 0.2)  # Golden color for coins
    coin_text = f"💰 Coins: {coins_collected} (Next upgrade: {coins_needed} more)"
    draw_text(10, WIN_H-120, coin_text)
    glColor3f(1, 1, 1)  # Reset to white
    # Key status 
    if current_level == 3:
        # Level 3: 
        proximity_text = "� Approach the dragon to begin battle!"
        if dragon_awake:
            glColor3f(1.0, 0.1, 0.1) 
            proximity_text = "⚔️ BATTLE MODE: Dodge dragon balls and attack!"
        else:
            glColor3f(0.7, 0.9, 1.0)  
        draw_text(10, WIN_H-144, proximity_text)
        glColor3f(1, 1, 1)  # Reset to white
        
        # Dragon status 
        if dragon_awake:
            glColor3f(1.0, 0.1, 0.1)  
            dragon_status = "🐉 DRAGON: AWAKE & HOSTILE! 🔥"
        else:
            glColor3f(0.6, 0.6, 0.6)  
            dragon_status = "🐉 Dragon: Sleeping... 😴"
        draw_text(10, WIN_H-168, dragon_status)
        glColor3f(1, 1, 1)  
        
        # Compass indicator 
        angle = player['angle_deg']
        if 337.5 <= angle or angle < 22.5:
            direction = "🧭 Facing: North ⬆️"
        elif 22.5 <= angle < 67.5:
            direction = "🧭 Facing: Northeast ↗️"
        elif 67.5 <= angle < 112.5:
            direction = "🧭 Facing: East ➡️"
        elif 112.5 <= angle < 157.5:
            direction = "🧭 Facing: Southeast ↘️"
        elif 157.5 <= angle < 202.5:
            direction = "🧭 Facing: South ⬇️"
        elif 202.5 <= angle < 247.5:
            direction = "🧭 Facing: Southwest ↙️"
        elif 247.5 <= angle < 292.5:
            direction = "🧭 Facing: West ⬅️"
        else:  # 292.5 <= angle < 337.5
            direction = "🧭 Facing: Northwest ↖️"
        
        glColor3f(0.7, 0.9, 1.0)  
        draw_text(10, WIN_H-192, direction)
        glColor3f(1, 1, 1)  
    elif current_level == 2:
        # Level 2
        if has_key:
            glColor3f(1.0, 0.8, 0.0)  
            key_text = f"🗝️ Keys: {keys_collected_level2}/{keys_needed_level2} - ALL COLLECTED!"
        else:
            remaining = keys_needed_level2 - keys_collected_level2
            if keys_collected_level2 > 0:
                glColor3f(0.0, 1.0, 1.0) 
                key_text = f"🔑 Keys: {keys_collected_level2}/{keys_needed_level2} - Find {remaining} more!"
            else:
                glColor3f(0.8, 0.8, 0.8)  
                key_text = f"🔍 Keys: 0/{keys_needed_level2} - Find {keys_needed_level2} keys!"
        draw_text(10, WIN_H-144, key_text)
        glColor3f(1, 1, 1)  
    else:
        # Level 1
        if has_key:
            glColor3f(1.0, 0.8, 0.0) 
            key_text = "🔑 Key: COLLECTED"
            draw_text(10, WIN_H-144, key_text)
            glColor3f(1, 1, 1)  
        else:
            glColor3f(0.8, 0.8, 0.8)  
            key_text = "🔑 Key: Find the key!"
            draw_text(10, WIN_H-144, key_text)
            glColor3f(1, 1, 1)  
    # Cheat mode indicator
    if cheat_view:
        glColor3f(1, 1, 0)  
        cheat_text = "CHEAT MODE: Noclip + Invincible"
        draw_text(10, WIN_H-168, cheat_text)
        glColor3f(1, 1, 1)  
    glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)
    glEnable(GL_DEPTH_TEST)

def draw_pause_menu() -> None:
    glDisable(GL_DEPTH_TEST)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix(); glLoadIdentity(); gluOrtho2D(0, WIN_W, 0, WIN_H)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix(); glLoadIdentity()
    
    glColor4f(0, 0, 0, 0.7) 
    glBegin(GL_QUADS)
    glVertex2f(0, 0)
    glVertex2f(WIN_W, 0)
    glVertex2f(WIN_W, WIN_H)
    glVertex2f(0, WIN_H)
    glEnd()
    
    glColor3f(1, 1, 1) 
    
    # Main pause title
    pause_title = "GAME PAUSED"
    title_x = WIN_W // 2 - len(pause_title) * 6  
    draw_text(title_x, WIN_H // 2 + 60, pause_title)
    
    # Instructions
    glColor3f(0.8, 0.8, 0.8) 
    instructions = [
        "Press ESC to resume",
        "Press R to restart game",
        "",
        "Controls:",
        "WASD - Move",
        "Mouse - Look around",
        "Left Click - Shoot",
        "V - Toggle minimap (disabled in Level 3)",
        "C - Toggle cheat mode",
        "P - Toggle third person"
    ]
    
    for i, instruction in enumerate(instructions):
        if instruction:  # Skip empty lines
            inst_x = WIN_W // 2 - len(instruction) * 4
            draw_text(inst_x, WIN_H // 2 + 20 - (i * 20), instruction)
    
    glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)
    glEnable(GL_DEPTH_TEST)

def check_player_levelup() -> None:
    global player_level, enemies_killed, max_player_level, enemies_needed_for_levelup, max_health
    
    if player_level < max_player_level:
        required_kills = enemies_needed_for_levelup[player_level - 1]
        
        if enemies_killed >= required_kills:
            # Level up!
            old_level = player_level
            old_max_health = max_health
            player_level += 1
            enemies_killed = 0 
            
            max_health += 5  
            player['health'] = max_health 
            
            print(f"🌟 LEVEL UP! Player Level: {old_level} → {player_level}")
            print(f"💚 Max Health increased: {old_max_health} → {max_health} (+5 HP)")
            print(f"❤️ Fully healed! Current Health: {player['health']}")
            
            if player_level < max_player_level:
                print(f"Next level requires {enemies_needed_for_levelup[player_level - 1]} enemy kills")
            else:
                print("🏆 MAX LEVEL REACHED!")
            
def advance_to_next_level() -> None:
    global current_level, player, bullets, enemies, health_kits, key_position, has_key, key_collected
    global coins, coin_spawn_timer, enemy_spawn_timer, health_kit_spawn_timer, game_won
    global keys_collected_level2, keys_collected_level3, victory_message_shown
    
    # Suraksha: Level 3 theke aage jabe na (final level)
    if current_level >= 3:
        # print("🔍 DEBUG: advance_to_next_level() blocked - Level 3 is final level!")  # Debug print - DISABLED
        return
    current_level += 1
    print(f"🏆 Level {current_level - 1} Complete! Advancing to Level {current_level}")    
    # game_won flag reset kore
    game_won = False
    victory_message_shown = False  # Reset victory message flag for new level    
    # Level number anujayi new level generate kore
    if current_level == 2:
        print("🔥 LEVEL 2: INCREASED DIFFICULTY!")
        print("📈 Changes: Larger maze, tougher enemies, 2 keys required, fewer health kits")
        init_maze(level2_maze_size, level2_maze_size)  # 41x41 maze
        keys_collected_level2 = 0  # Level 2 key counter reset
    elif current_level == 3:
        # Level 3: Dragon's Hoard arena
        print("🐉 LEVEL 3: THE DRAGON'S HOARD!")
        print("🔥 Face the mighty dragon boss in the treasure chamber!")
        print("📈 Changes: Arena combat, dragon boss, 3 keys required, treasure for cover")

        global exit_cell
        arena_size = level3_arena_size
        exit_cell = (arena_size - 2, arena_size - 2)
        keys_collected_level3 = 0  
    else:
        init_maze(MAZE_W, MAZE_H) 
    
    # Player position reset kore
    if current_level == 3:
        # Level 3: Player start arena edge e
        arena_size = level3_arena_size
        player['pos'] = [CELL * 2, CELL * 2]  
    else:
        player['pos'] = [CELL*1.5, CELL*1.5]
    
    player['angle_deg'] = 0.0
    player['pitch_deg'] = 0.0  
    # Entities clear kore kintu player progression rakha
    bullets = []
    enemies = []
    health_kits = []
    coins = []    
    # New level jonno key system reset
    key_position = None
    has_key = False
    key_collected = False   
    # Level onujayi key spawn kora
    if current_level == 3:
        # Level 3: Key lagbe na - dragon proximity e awake hobe
        print("🏛️ Enter the dragon's lair and face the beast!")
        print("🗺️ Minimap disabled - navigate by sight in the dragon's domain!")
        print("⚠️ Approach the dragon to begin the battle!")
    elif current_level == 2:
        # Level 2: 2 keys spawn kora
        spawn_multiple_keys(keys_needed_level2)
        print(f"🔑 Find {keys_needed_level2} keys to unlock the exit!")
    else:
        # Level 1: Single key
        spawn_key()
    
    # Timer reset kore
    enemy_spawn_timer = 0.0
    health_kit_spawn_timer = 0.0
    coin_spawn_timer = 0.0
    
    # New level jonno hazards initialize kora
    init_hazards()
    
    # Level progression message dekhano
    if current_level == 2:
        print(f"📍 Welcome to Level {current_level}! HARDCORE MODE ACTIVATED!")
        print("⚠️  DANGER: Moving blade traps and enhanced enemies!")
    else:
        print(f"📍 Welcome to Level {current_level}! Find the key and reach the exit!")
        print("⚠️  CAUTION: Watch out for spike traps!")

def reset_game() -> None:
    global player, game_over, game_won, fire_cooldown, recoil_pitch, recoil_z, recoil_t, muzzle_flash_t, bullets, enemies, score, enemy_spawn_timer
    global health_kits, health_kit_spawn_timer, key_position, has_key, key_collected, game_paused, current_level
    global player_level, enemies_killed, victory_message_shown
    
    current_level = 1
    
    player_level = 1
    enemies_killed = 0
    
    init_maze(MAZE_W, MAZE_H)
    player = {
        'pos': [CELL*1.5, CELL*1.5],
        'angle_deg': 0.0,
        'pitch_deg': 0.0,
        'speed': 220.0,
        'turn_speed': 120.0,
        'health': 100,
    }
    game_over = False
    game_won = False
    victory_message_shown = False  # Reset victory message flag
    game_paused = False  
    fire_cooldown = 0.0
    recoil_pitch = 0.0
    recoil_z = 0.0
    recoil_t = 0.0
    muzzle_flash_t = 0.0
    bullets = []  
    enemies = []  
    score = 0     
    health_kits = []  
    health_kit_spawn_timer = 0.0
    key_position = None  
    has_key = False  
    key_collected = False 
    spawn_key()  
    enemy_spawn_timer = 0.0 
    coins = [] 
    coins_collected = 0  
    max_health = 100  
    coin_spawn_timer = 0.0  
    init_hazards()

def check_win_lose() -> None:
    global game_over, game_won, current_level, max_levels, victory_message_shown
    
    # print(f"🔍 DEBUG: check_win_lose() called - Level: {current_level}, game_won: {game_won}")  # Debug print - DISABLED
    
    # Level 3 special case 
    if current_level == 3 and game_won and not victory_message_shown:
        print(f"🎉 Congratulations! You defeated the dragon and completed all {max_levels} levels!")
        print("🏆 You are the true champion of the dungeon!")
        victory_message_shown = True  # Prevent repeated messages
        # print("🔍 DEBUG: Level 3 victory condition triggered!")  # Debug print - DISABLED
        return
    
    # Traditional levels
    if not game_won and current_level != 3:
        if int(player['pos'][0]//CELL)==exit_cell[0] and int(player['pos'][1]//CELL)==exit_cell[1]:
            if has_key:
                if current_level >= max_levels:
                    game_won = True
                    print(f"🎉 Congratulations! You completed both levels and escaped the dungeon!")
                else:
                    advance_to_next_level()
            else:
                check_exit_access()
    if player['health'] <= 0:
        game_over = True

def draw_text(x, y, text, font=GLUT.GLUT_BITMAP_HELVETICA_18):
    glColor3f(1,1,1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    
    # Orthographic projection set kora window coordinates onujayi
    gluOrtho2D(0, WIN_W, 0, WIN_H) 

    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    # (x, y) screen coordinates e text draw kore
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    
    # Original projection & modelview restore kore
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_shapes():
    pass

def keyboardListener(key, x, y):
    global key_w, key_s, key_a, key_d, show_minimap, cheat_view, game_paused
    k = key.lower() if isinstance(key, bytes) else key
    
    # ESC key pause handle
    if key == b'\x1b':  
        game_paused = not game_paused
        return  
    # Pause thakle baki keys process kora hobena
    if game_paused:
        return
        
    if k == b'w': key_w = True
    if k == b's': key_s = True
    if k == b'a': key_a = True
    if k == b'd': key_d = True
    if k == b'v': show_minimap = not show_minimap
    if k == b'c': cheat_view = not cheat_view
    if k == b'r': reset_game()
    if k == b'p':
        global third_person
        third_person = not third_person
    if k == b'b':
        # HUD sway toggle
        global gun_sway_enabled
        gun_sway_enabled = not gun_sway_enabled

def keyboardUpListener(key, x, y):
    global key_w, key_s, key_a, key_d, game_paused
    
    if game_paused:
        return        
    k = key.lower() if isinstance(key, bytes) else key
    if k == b'w': key_w = False
    if k == b's': key_s = False
    if k == b'a': key_a = False
    if k == b'd': key_d = False

def specialKeyListener(key, x, y):
    global game_paused
    
    if game_paused:
        return
        
    if key == GLUT_KEY_UP:
        player['pitch_deg'] = clamp(player['pitch_deg'] + 2.0, -30.0, 30.0)
    if key == GLUT_KEY_DOWN:
        player['pitch_deg'] = clamp(player['pitch_deg'] - 2.0, -30.0, 30.0)

def mouseListener(button, state, x, y):
    global game_paused
    
    if game_paused:
        return
        
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        shoot()
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        global third_person
        third_person = not third_person

def setupCamera():
    if third_person:
        setup_tp_camera()
    else:
        setup_fp_camera()

def idle():
    global _last_time, game_paused
    now = time.time()
    if _last_time is None:
        _last_time = now
    dt = now - _last_time
    _last_time = now

    if not game_paused:
        update_player(dt)
        update_bullets(dt)  
        update_enemies(dt) 
        update_hazards(dt) 
        check_bullet_enemy_collisions()  
        if current_level == 3:
            check_bullet_dragon_collisions() 
            update_dragon_balls(dt)  
            check_dragon_ball_collisions()  
        check_enemy_player_collisions()  
        check_health_kit_pickups() 
        check_key_pickup()  
        check_coin_pickups()         
        # Enemy spawning
        global enemy_spawn_timer
        enemy_spawn_timer += dt
        enemy_spawn_rate = level2_enemy_spawn_rate if current_level == 2 else ENEMY_SPAWN_RATE
        if enemy_spawn_timer >= enemy_spawn_rate:
            spawn_enemy()
            enemy_spawn_timer = 0.0
        
        # Health kit spawning 
        global health_kit_spawn_timer
        health_kit_spawn_timer += dt
        health_kit_spawn_rate = level2_health_kit_spawn_rate if current_level == 2 else HEALTH_KIT_SPAWN_RATE
        if health_kit_spawn_timer >= health_kit_spawn_rate:
            spawn_health_kit()
            health_kit_spawn_timer = 0.0
        
        # Coin spawning
        global coin_spawn_timer
        coin_spawn_timer += dt
        if coin_spawn_timer >= COIN_SPAWN_RATE:
            spawn_coin()
            coin_spawn_timer = 0.0
        
        moving = key_w or key_s
        animate_gun(dt, moving, False)
        check_win_lose()

    glutPostRedisplay() #pause menu dekhanor jonno

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity() 
    glViewport(0, 0, WIN_W, WIN_H) 

    setupCamera()  

    draw_world()
    draw_player_world()
    draw_bullets()  
    draw_enemies()  
    if current_level == 3:
        draw_dragon_balls()  
    draw_hazards()  
    draw_health_kits() 
    draw_key()  
    draw_coins()  
    # HUD/UI
    glClear(GL_DEPTH_BUFFER_BIT)
    draw_crosshair()
    draw_minimap()
    draw_hud_text()

    if not third_person:
        draw_gun_hud()

    # Pause menu
    if game_paused:
        draw_pause_menu()

    # End states
    if game_over or game_won:
    # Using same trick: depth-only reset for overlay
        glMatrixMode(GL_PROJECTION)
        glPushMatrix(); glLoadIdentity(); gluOrtho2D(0, WIN_W, 0, WIN_H)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix(); glLoadIdentity()
        glColor3f(1,1,1)
        if current_level == 3 and game_won:
            msg = "🏆 DRAGON DEFEATED! YOU WIN! Press R to restart."
        else:
            msg = "Game Over. Press R to restart." if game_over else "Exit reached!"
        draw_text(WIN_W*0.5-140, WIN_H*0.5, msg)
        glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)

    # Swap buffers for smooth rendering
    glutSwapBuffers()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)  
    glutInitWindowSize(WIN_W, WIN_H)  
    glutInitWindowPosition(0, 0)  
    wind = glutCreateWindow(b"3D Maze FPS")  
    glutDisplayFunc(showScreen)  
    glutKeyboardFunc(keyboardListener)  
    glutKeyboardUpFunc(keyboardUpListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
    reset_game()

    glutMainLoop()

if __name__ == "__main__":
    main()



