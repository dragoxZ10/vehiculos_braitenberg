import pygame
import math
import os

# Inicializar pygame
pygame.init()

# --- Configuración de ventana ---
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Vehículo Braitenberg con Sensor de Proximidad 🚗📡")

# --- Colores ---
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 100, 100)
BLUE = (100, 150, 255)
GRAY = (50, 50, 50)

# --- Cargar imagen del vehículo ---
ruta_base = r"C:\Users\User2023\Documents\VsCode\LAB7\Imagen"
ruta_carro = os.path.join(ruta_base, "car.png")

if not os.path.exists(ruta_carro):
    raise FileNotFoundError(f"No se encontró la imagen del carro en:\n{ruta_carro}")

car_image = pygame.image.load(ruta_carro).convert_alpha()
car_image = pygame.transform.scale(car_image, (60, 40))

# --- Parámetros del robot y el objeto ---
robot_pos = [WIDTH // 2, HEIGHT // 2]
robot_angle = 0
object_pos = [WIDTH // 2, HEIGHT // 4]  # Objeto o estímulo

# --- Sensor de proximidad ---
def get_proximity():
    dx = robot_pos[0] - object_pos[0]
    dy = robot_pos[1] - object_pos[1]
    distancia = math.sqrt(dx ** 2 + dy ** 2)
    # Señal de proximidad inversa a la distancia
    proximidad = max(0, 1 - min(distancia, 300) / 300)  # 0 a 1
    return proximidad, distancia

# --- Movimiento del robot (comportamiento miedoso real) ---
def mover_robot():
    global robot_angle
    proximidad, distancia = get_proximity()

    # Mientras más cerca el objeto, más rápido huye
    velocidad = 1 + proximidad * 4  # velocidad base 1, máxima 5

    # Calcular dirección opuesta al objeto (huida)
    dx = robot_pos[0] - object_pos[0]
    dy = robot_pos[1] - object_pos[1]
    robot_angle = math.atan2(dy, dx)

    # Actualizar posición
    robot_pos[0] += math.cos(robot_angle) * velocidad
    robot_pos[1] += math.sin(robot_angle) * velocidad

    # Evitar que se salga de la pantalla
    robot_pos[0] = max(20, min(WIDTH - 20, robot_pos[0]))
    robot_pos[1] = max(20, min(HEIGHT - 20, robot_pos[1]))

    return proximidad, distancia, velocidad

# --- Bucle principal ---
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 20)
running = True
trayectoria = []

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Mover el objeto con el mouse (simula el estímulo)
    if pygame.mouse.get_pressed()[0]:
        object_pos = list(pygame.mouse.get_pos())

    proximidad, distancia, vel = mover_robot()
    trayectoria.append(tuple(robot_pos))

    # --- Dibujo ---
    screen.fill(GRAY)
    pygame.draw.circle(screen, RED, (int(object_pos[0]), int(object_pos[1])), 15)

    # Trayectoria
    if len(trayectoria) > 2:
        pygame.draw.lines(screen, BLUE, False, trayectoria, 2)

    # Dibujar el vehículo rotado
    rotated_car = pygame.transform.rotate(car_image, -math.degrees(robot_angle))
    rect = rotated_car.get_rect(center=(robot_pos[0], robot_pos[1]))
    screen.blit(rotated_car, rect.topleft)

    # Información
    info2 = font.render(f"Distancia: {distancia:.1f}px | Proximidad: {proximidad:.2f} | Velocidad: {vel:.2f}", True, WHITE)
    screen.blit(info2, (10, 10))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
