import pygame
import math
import os

# Inicializar pygame
pygame.init()

# --- Configuración de ventana ---
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Vehículo Braitenberg Agresivo")

# --- Colores ---
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 80, 80)
YELLOW = (255, 255, 100)

# --- Cargar imagen del carro ---
# DIRECCIÓN DE LA CARPETA DE LOS ARCHIVOS
ruta_base = r"C:\Users\User2023\Documents\VsCode\LAB7\Imagen"
ruta_carro = os.path.join(ruta_base, "car.png")

if not os.path.exists(ruta_carro):
    raise FileNotFoundError(f"⚠️ No se encontró la imagen en:\n{ruta_carro}")

car_image = pygame.image.load(ruta_carro).convert_alpha()
car_image = pygame.transform.scale(car_image, (60, 40))

# --- Parámetros iniciales ---
robot_pos = [WIDTH // 2, HEIGHT // 2]
robot_angle = 0
light_pos = [WIDTH // 2, HEIGHT // 4]
base_speed = 1.0
trayectoria = []

# --- Función de luz por sensor ---
def get_light_intensity(sensor_x, sensor_y):
    dx = sensor_x - light_pos[0]
    dy = sensor_y - light_pos[1]
    distancia = math.sqrt(dx ** 2 + dy ** 2)
    intensidad = max(0, 150 - distancia) / 150  # Normalizada [0,1]
    return intensidad

# --- Movimiento del robot ---
def mover_robot():
    global robot_angle, robot_pos

    # Posiciones de sensores (delante, separados a los lados)
    sensor_offset = 25
    sensor_angle_offset = math.pi / 6  # separación angular
    left_sensor_x = robot_pos[0] + math.cos(robot_angle + sensor_angle_offset) * sensor_offset
    left_sensor_y = robot_pos[1] + math.sin(robot_angle + sensor_angle_offset) * sensor_offset
    right_sensor_x = robot_pos[0] + math.cos(robot_angle - sensor_angle_offset) * sensor_offset
    right_sensor_y = robot_pos[1] + math.sin(robot_angle - sensor_angle_offset) * sensor_offset

    # Intensidades percibidas
    left_light = get_light_intensity(left_sensor_x, left_sensor_y)
    right_light = get_light_intensity(right_sensor_x, right_sensor_y)

    # Conexión cruzada (agresivo)
    left_wheel = base_speed + right_light * 4  # sensor derecho -> motor izquierdo
    right_wheel = base_speed + left_light * 4  # sensor izquierdo -> motor derecho

    # Movimiento diferencial
    linear_speed = (left_wheel + right_wheel) / 2
    angular_speed = (right_wheel - left_wheel) / 15.0

    robot_angle += angular_speed
    robot_pos[0] += math.cos(robot_angle) * linear_speed
    robot_pos[1] += math.sin(robot_angle) * linear_speed

    return left_light, right_light, left_wheel, right_wheel

# --- Bucle principal ---
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 20)
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Mover la luz con el mouse
    if pygame.mouse.get_pressed()[0]:
        light_pos = list(pygame.mouse.get_pos())

    ls, rs, vl, vr = mover_robot()
    trayectoria.append(tuple(robot_pos))
    
    # --- Dibujo ---
    screen.fill(BLACK)
    pygame.draw.circle(screen, YELLOW, (int(light_pos[0]), int(light_pos[1])), 15)  # Luz

    # Línea de trayectoria (roja)
    if len(trayectoria) > 1:
        pygame.draw.lines(screen, RED, False, trayectoria, 2)

    # Dibujar el robot
    rotated_car = pygame.transform.rotate(car_image, -math.degrees(robot_angle))
    rect = rotated_car.get_rect(center=(robot_pos[0], robot_pos[1]))
    screen.blit(rotated_car, rect.topleft)

    # texto informativo
    text1 = font.render(f"Left Sensor: {ls:.2f}     Rigth Sensor: {rs:.2f}      Vel Left: {vl:.2f}      Vel Rigth: {vr:.2f}", True, WHITE)
    screen.blit(text1, (10, 8))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
