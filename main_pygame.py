import requests
import pandas as pd
import pygame
import math
import random

# --- Data Acquisition ---
API_URL = "https://data.weather.gov.hk/weatherAPI/opendata/weather.php?dataType=fnd&lang=en"
data = requests.get(API_URL).json()

# --- Data Processing ---
temps = []
rainfall = []
for day in data['weatherForecast']:
    temps.append(int(day['forecastMaxtemp']['value']))
    psr = day.get('PSR', '').lower()
    if psr == 'high':
        rainfall.append(10)
    elif psr == 'medium':
        rainfall.append(6)
    elif psr == 'medium low':
        rainfall.append(4)
    elif psr == 'low':
        rainfall.append(2)
    else:
        rainfall.append(0)

# --- Pygame Visualization ---
WIDTH, HEIGHT = 900, 600
FPS = 60
BG_COLOR = (10, 10, 20)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Hong Kong Weather Art - Water Ripple & Glow')
clock = pygame.time.Clock()

mode = 0  # 0: temperature (particles), 1: rainfall (waves)
frame_idx = 0
running = True
current_day = 0  # Manual day advancement

star_phase = None
particles = None

# 每天独立配色和长度
DAY_COLORS = [
    (60, 220, 120),    # 1 绿
    (255, 120, 200),   # 2 粉
    (120, 180, 255),   # 3 蓝
    (255, 220, 120),   # 4 黄
    (180, 120, 255),   # 5 紫
    (255, 120, 120),   # 6 红
    (120, 255, 180),   # 7 青
    (255, 255, 80),    # 8 浅黄
    (80, 180, 255)     # 9 深蓝
]
DAY_LENGTHS = [
    120, 140, 160, 110, 180, 100, 170, 130, 150
]

def temp_to_color(temp, t_min, t_max):
    if temp <= 30:
        return (60, 220, 120)  # 绿色
    else:
        return (255, 120, 200)  # 粉红色

def rain_to_color(rain, r_min, r_max, day=None):
    # Color changes per day
    base_colors = [
        (60, 220, 120),  # green
        (255, 120, 200), # pink
        (120, 180, 255), # blue
        (255, 220, 120), # yellow
        (180, 120, 255), # purple
        (255, 120, 120), # red
        (120, 255, 180), # teal
    ]
    if day is not None:
        color = base_colors[day % len(base_colors)]
    else:
        color = (60, 220, 120) if rain <= 5 else (255, 120, 200)
    return color

def draw_star(surface, x, y, radius, color, border_color=None, border_width=2):
    points = []
    for i in range(10):
        angle = math.pi/2 + i*math.pi/5
        r = radius if i%2==0 else radius*0.45
        px = x + r*math.cos(angle)
        py = y - r*math.sin(angle)
        points.append((px, py))
    pygame.draw.polygon(surface, color, points)
    if border_color:
        pygame.draw.polygon(surface, border_color, points, border_width)

def draw_particles(temp, rain):
    t_min, t_max = min(temps), max(temps)
    t_min, t_max = min(temps), max(temps)
    n_particles = max(10, int(rain*2)+10)
    base_radius = 120 + rain*4
    # 一层同心圆分布，转速降低
    for i in range(n_particles):
        angle = 2*math.pi*i/n_particles + frame_idx*0.004
        r = base_radius + 18*math.sin(frame_idx/8 + i)
        x = int(WIDTH/2 + r*math.cos(angle))
        y = int(HEIGHT/2 + r*math.sin(angle))
        color = temp_to_color(temp, t_min, t_max)
        glow_color = (min(color[0]+80,255), min(color[1]+80,255), min(color[2]+80,255))
        # Draw glow
        for g in range(18, 0, -4):
            draw_star(screen, x, y, g, glow_color)
        # Draw particle
        draw_star(screen, x, y, 10, color, border_color=(255,255,255), border_width=2)

# 新增：触手晃动暂停控制
pause_waves = False

def draw_waves(temp, rain, mouse_x, mouse_y, day):
    center_x, center_y = WIDTH//2, HEIGHT//2+30
    n_arms = max(8, int(rain*1.2)+6)
    base_len = DAY_LENGTHS[day]
    endpoints = []
    for i in range(n_arms):
        # 晃动角度根据暂停状态决定
        if pause_waves:
            angle0 = 2*math.pi*i/n_arms
        else:
            angle0 = 2*math.pi*i/n_arms + 0.2*math.sin(frame_idx*0.02+i)
        points = [(center_x, center_y)]
        segs = 7 if rain < 7 else 9
        length = base_len
        angle = angle0
        for j in range(segs):
            if not pause_waves:
                angle += 0.18*math.sin(frame_idx*0.04 + i*0.7 + j*0.5)
            length_j = length * (0.7 + 0.18*math.sin(frame_idx*0.03 + i + j*0.8))
            x = points[-1][0] + int(length_j * math.cos(angle))
            y = points[-1][1] + int(length_j * math.sin(angle))
            points.append((x, y))
            length *= 0.7
        for k in range(len(points)-1):
            t = k/(len(points)-2) if len(points)>2 else 0
            color = DAY_COLORS[day]
            color = tuple(int(c*(0.6+0.4*t)) for c in color)
            pygame.draw.line(screen, color, points[k], points[k+1], max(2, 8-k))
        end_x, end_y = points[-1]
        endpoints.append((end_x, end_y))
        pygame.draw.circle(screen, (255,255,255), (end_x, end_y), 10, 0)
        pupil_offset = 7
        pupil_angle = math.atan2(mouse_y - end_y, mouse_x - end_x) if (mouse_x != end_x or mouse_y != end_y) else angle0
        px = int(end_x + pupil_offset * math.cos(pupil_angle))
        py = int(end_y + pupil_offset * math.sin(pupil_angle))
        pygame.draw.circle(screen, (30,30,40), (px, py), 4, 0)
    return endpoints

def draw_button():
    btn_rect = pygame.Rect(WIDTH-180, HEIGHT-70, 160, 48)
    pygame.draw.rect(screen, (255, 230, 180), btn_rect, border_radius=18)
    pygame.draw.rect(screen, (255, 180, 70), btn_rect, 3, border_radius=18)
    font = pygame.font.SysFont('Arial', 24, bold=True)
    label = font.render('Switch Mode', True, (40, 40, 40))
    screen.blit(label, (WIDTH-160, HEIGHT-58))
    return btn_rect

while running:
    # 动画流程控制
    day = current_day
    temp = temps[day]
    rain = rainfall[day]
    mouse_x, mouse_y = pygame.mouse.get_pos()
    endpoints = draw_waves(temp, rain, mouse_x, mouse_y, day)
    title = f"Day {day+1}: Temp={temp}°C, Rainfall={rain}mm"
    font = pygame.font.SysFont('Arial', 22)
    text = font.render(title, True, (255,255,255))
    screen.blit(text, (40, 30))
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            center_x, center_y = WIDTH//2, HEIGHT//2+30
            if event.button == 1:  # 左键
                if (mx-center_x)**2 + (my-center_y)**2 < 80**2:
                    if current_day < len(temps)-1:
                        current_day += 1
                        frame_idx = 0
                    else:
                        current_day = 0
                        frame_idx = 0
            elif event.button == 3:  # 右键
                pause_waves = not pause_waves
    pygame.display.flip()
    frame_idx += 1
    clock.tick(FPS)
pygame.quit()
