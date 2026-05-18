import tkinter as tk
import math
import random

# Создание окна
root = tk.Tk()
root.title("Nedizblox - Retro Roblox Style Game")
root.geometry("1024x768")

# Холст для рисования
canvas = tk.Canvas(root, width=1024, height=768, bg='#87CEEB')
canvas.pack()
canvas.focus_set()

# Инициализация данных холста
canvas.data = {'keys': []}

# Игрок
player = {'x': 0, 'y': 0, 'angle': 0, 'health': 100}

# Мир (стены)
walls = [
    {'x': -5, 'z': -5, 'w': 10, 'h': 1},
    {'x': -5, 'z': 5, 'w': 10, 'h': 1},
    {'x': -5, 'z': -5, 'w': 1, 'h': 10},
    {'x': 5, 'z': -5, 'w': 1, 'h': 10},
    {'x': -3, 'z': -3, 'w': 2, 'h': 2},
]

# Противники
enemies = [
    {'x': 2, 'z': 2, 'health': 30, 'color': '#FF4444', 'size': 0.8}
]

# Кубовые блоки (как в старом Roblox)
cubes = [
    {'x': -2, 'z': -2, 'y': 0.5, 'color': '#FF44AA'},
    {'x': 3, 'z': -1, 'y': 0.5, 'color': '#44FFAA'},
    {'x': 0, 'z': 3, 'y': 1, 'color': '#AA44FF'},
]

# Сборные модели (деньги/монетки)
coins = [
    {'x': -1, 'z': 0, 'collected': False},
    {'x': 1, 'z': 1, 'collected': False},
    {'x': -2, 'z': 3, 'collected': False},
]

score = 0

# Функция для 3D проекции
def project_3d(x, z, y=0):
    fov = 256
    screen_center_x = 512
    screen_center_y = 384
    
    dx = x - player['x']
    dz = z - player['y']
    dist = math.sqrt(dx*dx + dz*dz)
    
    if dist < 0.1:
        dist = 0.1
    
    angle_player = player['angle']
    angle_point = math.atan2(dz, dx)
    angle_diff = angle_point - angle_player
    
    screen_x = screen_center_x + (math.sin(angle_diff) * fov * 2 / dist)
    screen_y = screen_center_y - (y * fov / dist) + fov / dist
    
    size = min(100, max(10, int(fov / dist * 2)))
    
    return int(screen_x), int(screen_y), size, dist

# Отрисовка неба и земли
def draw_sky_ground():
    canvas.create_rectangle(0, 0, 1024, 384, fill='#87CEEB', outline='')
    canvas.create_rectangle(0, 384, 1024, 768, fill='#8B7355', outline='')
    
    # Клеточная текстура земли как в старом Roblox
    for i in range(0, 1024, 50):
        canvas.create_line(i, 384, i, 768, fill='#7B6345', width=1)
    for i in range(384, 768, 50):
        canvas.create_line(0, i, 1024, i, fill='#7B6345', width=1)

# Отрисовка стен
def draw_walls():
    for wall in walls:
        for angle_offset in range(-20, 21, 10):
            angle = player['angle'] + math.radians(angle_offset)
            for dist in range(1, 20):
                x = player['x'] + math.cos(angle) * dist
                z = player['y'] + math.sin(angle) * dist
                
                wx = wall['x']
                wz = wall['z']
                
                if (wx <= x <= wx + wall['w'] or wx <= x <= wx + wall['w']) and \
                   (wz <= z <= wz + wall['h'] or wz <= z <= wz + wall['h']):
                    height = 200 / dist
                    y_top = 384 - height
                    y_bottom = 384 + height
                    x_pos = 512 + angle_offset * 8
                    
                    if 0 <= x_pos < 1024:
                        canvas.create_rectangle(x_pos-4, y_top, x_pos+4, y_bottom, 
                                               fill='#8B4513', outline='#654321')

# Отрисовка кубов
def draw_cubes():
    for cube in cubes:
        screen_x, screen_y, size, dist = project_3d(cube['x'], cube['z'], cube['y'])
        if dist < 10:
            canvas.create_rectangle(screen_x-size//2, screen_y-size//2,
                                  screen_x+size//2, screen_y+size//2,
                                  fill=cube['color'], outline='black', width=2)

# Отрисовка противников
def draw_enemies():
    for enemy in enemies:
        if enemy['health'] > 0:
            screen_x, screen_y, size, dist = project_3d(enemy['x'], enemy['z'], 0.5)
            if dist < 8:
                canvas.create_rectangle(screen_x-size//2, screen_y-size//2,
                                      screen_x+size//2, screen_y+size//2,
                                      fill=enemy['color'], outline='black', width=2)
                # Лицо противника
                canvas.create_text(screen_x, screen_y, text='😠', font=('Arial', size//2))

# Отрисовка монет
def draw_coins():
    for i, coin in enumerate(coins):
        if not coin['collected']:
            screen_x, screen_y, size, dist = project_3d(coin['x'], coin['z'], 0.3)
            if dist < 8:
                canvas.create_rectangle(screen_x-size//2, screen_y-size//2,
                                      screen_x+size//2, screen_y+size//2,
                                      fill='#FFD700', outline='#FFA500', width=2)
                canvas.create_text(screen_x, screen_y, text='★', font=('Arial', size//2))

# Отображение интерфейса
def draw_ui():
    canvas.create_rectangle(10, 10, 310, 70, fill='black', outline='white', width=2)
    canvas.create_text(160, 30, text=f'NEDIZBLOX', fill='white', 
                      font=('Courier', 14, 'bold'))
    canvas.create_text(160, 55, text=f'Здоровье: {player["health"]}  Счет: {score}', 
                      fill='#00FF00', font=('Courier', 12))

# Обработка движений
def handle_movement():
    global score
    keys = canvas.data.get('keys', [])
    
    new_x, new_z = player['x'], player['y']
    speed = 0.1
    
    if 'w' in keys:
        new_x += math.cos(player['angle']) * speed
        new_z += math.sin(player['angle']) * speed
    if 's' in keys:
        new_x -= math.cos(player['angle']) * speed
        new_z -= math.sin(player['angle']) * speed
    if 'a' in keys:
        new_x += math.cos(player['angle'] + math.pi/2) * speed
        new_z += math.sin(player['angle'] + math.pi/2) * speed
    if 'd' in keys:
        new_x += math.cos(player['angle'] - math.pi/2) * speed
        new_z += math.sin(player['angle'] - math.pi/2) * speed
    
    # Коллизия со стенами
    collision = False
    for wall in walls:
        if (wall['x'] - 0.5 <= new_x <= wall['x'] + wall['w'] + 0.5 and
            wall['z'] - 0.5 <= new_z <= wall['z'] + wall['h'] + 0.5):
            collision = True
            break
    
    if not collision and -10 <= new_x <= 10 and -10 <= new_z <= 10:
        player['x'], player['y'] = new_x, new_z
    
    # Сбор монет
    for coin in coins:
        if not coin['collected']:
            if abs(player['x'] - coin['x']) < 0.5 and abs(player['y'] - coin['z']) < 0.5:
                coin['collected'] = True
                score += 10

# Атака
def attack(event):
    for enemy in enemies:
        if enemy['health'] > 0:
            dist = math.sqrt((player['x'] - enemy['x'])**2 + (player['y'] - enemy['z'])**2)
            if dist < 1.5:
                enemy['health'] -= 25
                if enemy['health'] <= 0:
                    global score
                    score += 50

# Атака противников
def enemy_attack():
    for enemy in enemies:
        if enemy['health'] > 0:
            dist = math.sqrt((player['x'] - enemy['x'])**2 + (player['y'] - enemy['z'])**2)
            if dist < 1.2:
                player['health'] -= 0.5

# Управление мышью
mouse_x = 512

def mouse_move(event):
    global mouse_x
    diff = event.x - mouse_x
    player['angle'] += diff * 0.01
    mouse_x = event.x

def key_press(event):
    if 'keys' not in canvas.data:
        canvas.data['keys'] = []
    if event.keysym.lower() not in canvas.data['keys']:
        canvas.data['keys'].append(event.keysym.lower())

def key_release(event):
    if 'keys' in canvas.data:
        if event.keysym.lower() in canvas.data['keys']:
            canvas.data['keys'].remove(event.keysym.lower())

canvas.bind('<Motion>', mouse_move)
canvas.bind('<KeyPress>', key_press)
canvas.bind('<KeyRelease>', key_release)
canvas.bind('<space>', attack)

# Основной игровой цикл
def game_loop():
    if player['health'] > 0:
        handle_movement()
        enemy_attack()
        
        canvas.delete('all')
        draw_sky_ground()
        draw_walls()
        draw_cubes()
        draw_enemies()
        draw_coins()
        draw_ui()
        
        # ХПБ врагов
        for i, enemy in enumerate(enemies):
            if enemy['health'] > 0:
                screen_x, screen_y, size, dist = project_3d(enemy['x'], enemy['z'], 1)
                if dist < 8:
                    canvas.create_rectangle(screen_x-size//2, screen_y-size-10,
                                          screen_x+size//2, screen_y-size,
                                          fill='red', outline='')
                    health_width = (enemy['health'] / 100) * size
                    canvas.create_rectangle(screen_x-size//2, screen_y-size-10,
                                          screen_x-size//2 + health_width, screen_y-size,
                                          fill='lime', outline='')
        
        root.after(50, game_loop)
    else:
        canvas.delete('all')
        canvas.create_text(512, 384, text='GAME OVER', fill='red', 
                          font=('Arial', 48, 'bold'))
        canvas.create_text(512, 450, text=f'Счет: {score}', fill='white', 
                          font=('Arial', 24))
        canvas.create_text(512, 500, text='Нажмите F5 для перезапуска', fill='white', 
                          font=('Arial', 16))

def restart(event):
    if event.keysym == 'F5':
        global player, enemies, coins, score
        player = {'x': 0, 'y': 0, 'angle': 0, 'health': 100}
        enemies = [{'x': 2, 'z': 2, 'health': 30, 'color': '#FF4444', 'size': 0.8}]
        coins = [
            {'x': -1, 'z': 0, 'collected': False},
            {'x': 1, 'z': 1, 'collected': False},
            {'x': -2, 'z': 3, 'collected': False},
        ]
        score = 0
        canvas.data['keys'] = []
        game_loop()

canvas.bind('<F5>', restart)

print("Nedizblox - Игра запущена!")
print("Управление: WASD - движение, пробел - атака, мышь - поворот камеры")
print("Нажмите F5 для перезапуска игры")

game_loop()
root.mainloop()