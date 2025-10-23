import pygame
import math
import os
import random

# ---------------- Inicialización ----------------
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Vehículo Braitenberg Explorador")

# Colores
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 100)
CYAN = (0, 255, 255)

# Ruta y carga de imagen
# DIRECCIÓN DE LA CARPETA DE LOS ARCHIVOS
ruta_base = r"C:\Users\User2023\Documents\VsCode\LAB7\Imagen"
car_path = os.path.join(ruta_base, "car.png")
if not os.path.exists(car_path):
    raise FileNotFoundError(f"No se encontró '{car_path}'. Coloca 'car.png' en esa carpeta.")
car_image = pygame.image.load(car_path).convert_alpha()
car_image = pygame.transform.scale(car_image, (60, 40))

# ---------------- Parámetros del robot y la luz ----------------
robot_pos = [WIDTH // 2 + 50, HEIGHT // 2 + 50]  # posición inicial
robot_angle = 0.0
light_pos = [WIDTH // 2, HEIGHT // 4]
base_speed = 2.0      # velocidad base
gain = 0.03           # ganancia sensor->rueda (ajustable)
turn_gain = 0.06      # factor que convierte diferencia ruedas en rotación
noise_level = 0.02    # ruido pequeño para evitar estados estacionarios

# Trail (trayectoria)
trail = []
MAX_TRAIL = 1000

# ---------------- Funciones ----------------
def light_intensity(sensor_pos):
    """Intensidad de luz (0..100) inversamente proporcional a la distancia."""
    dx = sensor_pos[0] - light_pos[0]
    dy = sensor_pos[1] - light_pos[1]
    dist = math.hypot(dx, dy)
    # evitar división por cero y escalar
    return max(0.0, 100.0 - dist / 4.0)

def limit_position(p):
    """Mantener el robot dentro de la pantalla (con pequeño rebote visual)."""
    p[0] = max(0 + 5, min(WIDTH - 5, p[0]))
    p[1] = max(0 + 5, min(HEIGHT - 5, p[1]))


# ---------------- Bucle principal ----------------
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 18)
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Mover fuente de luz con el mouse (clic izquierdo)
    if pygame.mouse.get_pressed()[0]:
        light_pos = list(pygame.mouse.get_pos())

    # ---- sensores (dos sensores delante, desplazados a izquierda/derecha) ----
    sensor_offset = 22  # distancia sensor del centro
    sensor_ahead = 28   # cuánto adelante están los sensores
    left_sensor = [
        robot_pos[0] + math.cos(robot_angle + 0.4) * sensor_ahead - math.sin(robot_angle + 0.4) * sensor_offset,
        robot_pos[1] + math.sin(robot_angle + 0.4) * sensor_ahead + math.cos(robot_angle + 0.4) * sensor_offset,
    ]
    right_sensor = [
        robot_pos[0] + math.cos(robot_angle - 0.4) * sensor_ahead - math.sin(robot_angle - 0.4) * (-sensor_offset),
        robot_pos[1] + math.sin(robot_angle - 0.4) * sensor_ahead + math.cos(robot_angle - 0.4) * (-sensor_offset),
    ]

    # ---- lectura de luz en cada sensor ----
    ls = light_intensity(left_sensor)
    rs = light_intensity(right_sensor)

    # ---- conexión cruzada: left sensor aumenta rueda derecha, right sensor aumenta rueda izquierda ----
    # Esto favorece el rodeo/curvas alrededor de la fuente
    left_wheel = base_speed + rs * gain
    right_wheel = base_speed + ls * gain

    # agregar ruido pequeño para romper simetrías
    left_wheel += random.uniform(-noise_level, noise_level)
    right_wheel += random.uniform(-noise_level, noise_level)

    # ---- cálculo rotación y avance ----
    angular_change = (right_wheel - left_wheel) * turn_gain
    robot_angle += angular_change

    vel = (left_wheel + right_wheel) / 2.0
    robot_pos[0] += math.cos(robot_angle) * vel
    robot_pos[1] += math.sin(robot_angle) * vel

    # limitar posición (evita salir de pantalla)
    limit_position(robot_pos)

    # guardar punto en trail
    trail.append((int(robot_pos[0]), int(robot_pos[1])))
    if len(trail) > MAX_TRAIL:
        trail.pop(0)

    # ---------------- Dibujo ----------------
    screen.fill(BLACK)
    # dibujar trail (línea)
    if len(trail) > 1:
        pygame.draw.lines(screen, (80, 180, 80), False, trail, 2)

    # dibujar fuente de luz
    pygame.draw.circle(screen, YELLOW, (int(light_pos[0]), int(light_pos[1])), 16)

    # dibujar sensores (visual)
    pygame.draw.circle(screen, CYAN, (int(left_sensor[0]), int(left_sensor[1])), 4)
    pygame.draw.circle(screen, CYAN, (int(right_sensor[0]), int(right_sensor[1])), 4)

    # dibujar robot (imagen rotada)
    rotated = pygame.transform.rotate(car_image, -math.degrees(robot_angle))
    rect = rotated.get_rect(center=(robot_pos[0], robot_pos[1]))
    screen.blit(rotated, rect.topleft)

    # texto informativo
    text1 = font.render(f"Left Sensor: {ls:.1f}  Rigth Sensor: {rs:.1f}  Vel Left: {left_wheel:.2f}  Vel Rigth: {right_wheel:.2f}", True, WHITE)
    screen.blit(text1, (10, 8))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
