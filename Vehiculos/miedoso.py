import pygame
import math
import os

# ---------------- Inicialización ----------------
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Vehículo Braitenberg Miedoso")

# Colores
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 100)
CYAN = (100, 255, 255)

# Rutas
# DIRECCIÓN DE LA CARPETA DE LOS ARCHIVOS
ruta_base = r"C:\Users\User2023\Documents\VsCode\LAB7\Imagen"
ruta_carro = os.path.join(ruta_base, "car.png")
if not os.path.exists(ruta_carro):
    raise FileNotFoundError(f"No se encontró '{ruta_carro}'. Pon car.png en {ruta_base}")

car_image = pygame.image.load(ruta_carro).convert_alpha()
car_image = pygame.transform.scale(car_image, (60, 40))

# ---------------- Parámetros del robot ----------------
robot_pos = [WIDTH // 2, HEIGHT // 1.5]
robot_angle = 0.0        # orientación visual del robot (radianes)
light_pos = [WIDTH // 2, HEIGHT // 4]
base_speed = 2.0        # velocidad base (ajustar)
wheel_gain = 4.5         # cuánto influye la luz en las ruedas
turn_smooth = 0.18       # cuánto suaviza la orientación hacia la dirección de huida
trayectoria = []
MAX_TRAIL = 1000

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 18)

# ---------------- Funciones utilitarias ----------------
def normalize(v):
    return max(0.0, min(1.0, v))

def get_sensor_light(sensor_x, sensor_y):
    dx = sensor_x - light_pos[0]
    dy = sensor_y - light_pos[1]
    dist = math.hypot(dx, dy)
    # intensidad normalizada; más cerca => mayor intensidad
    return normalize(1.0 - dist / 300.0)

def angle_diff(target, source):
    """Devuelve la diferencia angular target-source en rango [-pi, pi]"""
    a = (target - source + math.pi) % (2 * math.pi) - math.pi
    return a

# ---------------- Movimiento miedoso (corregido) ----------------
def mover_robot():
    global robot_angle, robot_pos

    # sensores delante a ambos lados
    sensor_offset = 28
    sensor_forward = 28
    left_sensor = [
        robot_pos[0] + math.cos(robot_angle + 0.35) * sensor_forward - math.sin(robot_angle + 0.35) * sensor_offset,
        robot_pos[1] + math.sin(robot_angle + 0.35) * sensor_forward + math.cos(robot_angle + 0.35) * sensor_offset
    ]
    right_sensor = [
        robot_pos[0] + math.cos(robot_angle - 0.35) * sensor_forward - math.sin(robot_angle - 0.35) * (-sensor_offset),
        robot_pos[1] + math.sin(robot_angle - 0.35) * sensor_forward + math.cos(robot_angle - 0.35) * (-sensor_offset)
    ]

    ls = get_sensor_light(left_sensor[0], left_sensor[1])   # [0,1]
    rs = get_sensor_light(right_sensor[0], right_sensor[1]) # [0,1]

    # Conexión directa: left sensor -> left wheel, right sensor -> right wheel
    left_wheel = base_speed + ls * wheel_gain
    right_wheel = base_speed + rs * wheel_gain

    # velocidad lineal resultante (más luz => más velocidad de escape)
    linear_speed = (left_wheel + right_wheel) / 2.0

    # calcular ángulo de huida (opuesto a la luz)
    angle_to_light = math.atan2(light_pos[1] - robot_pos[1], light_pos[0] - robot_pos[0])
    flee_angle = (angle_to_light + math.pi)  # opuesto

    # mover en la dirección de huida
    robot_pos[0] += math.cos(flee_angle) * linear_speed
    robot_pos[1] += math.sin(flee_angle) * linear_speed

    # limitar dentro de la pantalla
    robot_pos[0] = max(10, min(WIDTH - 10, robot_pos[0]))
    robot_pos[1] = max(10, min(HEIGHT - 10, robot_pos[1]))

    # orientar visualmente hacia la dirección de huida de forma suave
    diff = angle_diff(flee_angle, robot_angle)
    robot_angle += diff * turn_smooth

    return ls, rs, left_wheel, right_wheel, left_sensor, right_sensor


# ---------------- Bucle principal ----------------
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # mover la luz con click izquierdo
    if pygame.mouse.get_pressed()[0]:
        light_pos = list(pygame.mouse.get_pos())

    # teclas para ajustar velocidad base en tiempo real (opcional)
    keys = pygame.key.get_pressed()
    if keys[pygame.K_UP]:
        base_speed += 0.01
    if keys[pygame.K_DOWN]:
        base_speed = max(0.0, base_speed - 0.01)

    ls, rs, vl, vr, l_sensor_pos, r_sensor_pos = mover_robot()

    # guardar trayectoria
    trayectoria.append((int(robot_pos[0]), int(robot_pos[1])))
    if len(trayectoria) > MAX_TRAIL:
        trayectoria.pop(0)

    # ------- DIBUJO -------
    screen.fill(BLACK)

    # trayectoria
    if len(trayectoria) > 1:
        pygame.draw.lines(screen, CYAN, False, trayectoria, 2)

    # luz
    pygame.draw.circle(screen, YELLOW, (int(light_pos[0]), int(light_pos[1])), 14)

    # sensores (visual)
    pygame.draw.circle(screen, (0,200,200), (int(l_sensor_pos[0]), int(l_sensor_pos[1])), 4)
    pygame.draw.circle(screen, (0,200,200), (int(r_sensor_pos[0]), int(r_sensor_pos[1])), 4)

    # dibujar robot (rotado)
    rotated = pygame.transform.rotate(car_image, -math.degrees(robot_angle))
    rect = rotated.get_rect(center=(robot_pos[0], robot_pos[1]))
    screen.blit(rotated, rect.topleft)

    # texto
    text2 = font.render(f"Left Sensor: {ls:.2f}     Rigth Sensor: {rs:.2f}      Vel Left: {vl:.2f}      Vel Rigth: {vr:.2f}     Velocidad Base: {base_speed:.2f}", True, WHITE)
    screen.blit(text2, (10, 8))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
