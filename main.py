import requests
import pandas as pd
import random
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button

# --- Data Acquisition ---
API_URL = "https://data.weather.gov.hk/weatherAPI/opendata/weather.php?dataType=fnd&lang=en"
response = requests.get(API_URL)
data = response.json()

# --- Data Processing ---
temps = []
rainfall = []
for day in data['weatherForecast']:
    temps.append(int(day['forecastMaxtemp']['value']))
    # 估算降雨量：如果描述中有 'showers' 或 'rain', 设为 10，否则为 0
    weather_desc = day.get('forecastWeather', '').lower()
    if 'shower' in weather_desc or 'rain' in weather_desc:
        rainfall.append(10)
    else:
        rainfall.append(0)

# --- Artistic Visualization with matplotlib ---

fig, ax = plt.subplots(figsize=(9, 6))
fig.patch.set_facecolor('black')
ax.set_facecolor('black')
plt.axis('off')
scat = ax.scatter([], [], s=[], c=[])

# 交互选项：0=温度驱动，1=降水驱动
mode = [0]  # 用列表包裹以便闭包修改

def temp_to_color(temp, t_min, t_max):
    # Blue to red
    r = (temp - t_min) / (t_max - t_min)
    return (r, 0.2, 1 - r)

def rain_to_color(rain, r_min, r_max):
    # 少雨为青色，多雨为紫色
    v = (rain - r_min) / (r_max - r_min) if r_max > r_min else 0
    return (0.5 + 0.5*v, 0.2, 0.5 + 0.5*(1-v))

def init():
    # 初始化为 shape (0,2) 的空数组，避免索引错误
    import numpy as np
    scat.set_offsets(np.empty((0,2)))
    scat.set_sizes([])
    scat.set_color([])
    return scat,

def animate(frame_idx):
    ax.clear()
    ax.set_facecolor('black')
    plt.axis('off')
    day = frame_idx % len(temps)
    temp = temps[day]
    rain = rainfall[day]
    t_min, t_max = min(temps), max(temps)
    r_min, r_max = min(rainfall), max(rainfall)
    # 粒子参数
    if mode[0] == 0:
        n_particles = max(8, int(rain * 3) + 8)  # 粒子更稀疏
        base_radius = 0.3 + 0.1 * np.sin(frame_idx/5) + rain * 0.01
        base_size = rain*30+20
        # 彩色渐变：温度映射到色环，防止除零
        temp_norm = (temp-t_min)/(t_max-t_min) if t_max > t_min else 0.5
        colors = [plt.cm.hsv((temp_norm + i/n_particles)%1.0) for i in range(n_particles)]
    else:
        n_particles = max(8, int(temp * 0.7) + 8)
        base_radius = 0.3 + 0.1 * np.cos(frame_idx/7) + temp * 0.01
        base_size = temp*7+10
        # 彩色渐变：降水映射到色环，防止除零
        rain_norm = (rain-r_min)/(r_max-r_min) if r_max > r_min else 0.5
        colors = [plt.cm.hsv((rain_norm + i/n_particles)%1.0) for i in range(n_particles)]
    # 水波扩散参数
    theta = np.linspace(0, 2*np.pi, n_particles, endpoint=False)
    wave_speed = 0.012 + 0.008 * np.sin(frame_idx/60)
    wave_radius = base_radius + 0.18 * np.sin(frame_idx*wave_speed + theta*2)
    xs = 0.5 + wave_radius * np.cos(theta)
    ys = 0.5 + wave_radius * np.sin(theta)
    sizes = [base_size + 18*np.sin(frame_idx/2 + i) for i in range(n_particles)]
    # 光晕径向渐变
    def radial_glow(ax, center, max_radius, color, alpha=0.12, steps=8):
        for r in np.linspace(max_radius*0.5, max_radius, steps):
            ax.add_patch(plt.Circle(center, r, color=color, alpha=alpha*(1-r/max_radius), zorder=1))
    # 温度模式：水波粒子+光晕
    if mode[0] == 0:
        for i in range(n_particles):
            ax.scatter(xs[i], ys[i], s=max(30, sizes[i]), c=[colors[i]], alpha=0.6, edgecolors='white', linewidths=1.0, zorder=3)
            radial_glow(ax, (xs[i], ys[i]), 0.08+0.03*np.sin(frame_idx/12+i/2), colors[i], alpha=0.13, steps=8)
    else:
        # 湿度模式：水波线条+光晕
        for i in range(n_particles):
            ax.plot([0.5, xs[i]], [0.5, ys[i]], color=colors[i], alpha=0.32, linewidth=3, zorder=2)
            radial_glow(ax, (xs[i], ys[i]), 0.09+0.03*np.cos(frame_idx/14+i/2), colors[i], alpha=0.10, steps=6)
    if mode[0] == 0:
        ax.set_title(f"Day {day+1}: Temp={temp}°C, Rainfall={rain}mm (Mode: Temperature)", color='white', fontsize=16)
    else:
        ax.set_title(f"Day {day+1}: Temp={temp}°C, Rainfall={rain}mm (Mode: Rainfall)", color='white', fontsize=16)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    return scat,

# 添加交互按钮
def switch_mode(event):
    mode[0] = 1 - mode[0]

ax_button = plt.axes([0.75, 0.02, 0.22, 0.08])
btn = Button(ax_button, 'Switch Mode', color='#222', hovercolor='#ffb347')
btn.label.set_fontsize(15)
btn.label.set_color('#222')
btn.ax.set_facecolor('#fffbe6')
for spine in btn.ax.spines.values():
    spine.set_visible(False)
# 圆角和阴影（通过patch属性）
btn.ax.patch.set_alpha(0.95)
btn.ax.patch.set_edgecolor('#ffb347')
btn.ax.patch.set_linewidth(2)
try:
    btn.ax.patch.set_boxstyle('round,pad=0.3,rounding_size=12')
except Exception:
    pass
btn.on_clicked(switch_mode)

ani = FuncAnimation(fig, animate, frames=len(temps)*200, init_func=init, interval=40, blit=False, repeat=True)
plt.show()  # 不阻塞主线程，按钮可交互
