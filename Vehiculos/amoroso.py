import pygame
import math
import os

# Inicializar pygame
pygame.init()

# --- Configuración de ventana ---
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Vehículo Braitenberg Amoroso")

# --- Colores ---
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 100)
BLUE = (100, 150, 255)

# --- Cargar imagen del carro ---
# DIRECCIÓN DE LA CARPETA DE LOS ARCHIVOS
ruta_base = r"C:\Users\User2023\Documents\VsCode\LAB7\Imagen"
ruta_carro = os.path.join(ruta_base, "car.png")

if not os.path.exists(ruta_carro):
    raise FileNotFoundError(f"⚠️ No se encontró la imagen en:\n{ruta_carro}\n"
                            f"Asegúrate de que el archivo se llame 'car.png' y esté en esa carpeta.")

car_image = pygame.image.load(ruta_carro).convert_alpha()
car_image = pygame.transform.scale(car_image, (60, 40))

# --- Parámetros del robot y la luz ---
robot_pos = [WIDTH // 2, HEIGHT // 2]
robot_angle = 0
light_pos = [WIDTH // 2, HEIGHT // 4]
base_speed = 1.0

# --- Trayectoria del robot ---
trayectoria = []

# --- Función de luz ---
def get_ambient_light():
    dx = robot_pos[0] - light_pos[0]
    dy = robot_pos[1] - light_pos[1]
    distancia = math.sqrt(dx ** 2 + dy ** 2)
    luz = max(0, 100 - distancia / 5)
    return luz

# --- Movimiento del robot ---
def mover_robot():
    global robot_angle
    luz = get_ambient_light()
    velocidad = base_speed + luz * 0.05  # más luz → más rápido (amoroso)

    dx = light_pos[0] - robot_pos[0]
    dy = light_pos[1] - robot_pos[1]
    robot_angle = math.atan2(dy, dx)

    robot_pos[0] += math.cos(robot_angle) * velocidad
    robot_pos[1] += math.sin(robot_angle) * velocidad

    return luz, velocidad

# --- Bucle principal ---
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 20)
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Mover fuente de luz con el mouse
    if pygame.mouse.get_pressed()[0]:
        light_pos = list(pygame.mouse.get_pos())

    # Actualizar movimiento
    luz, vel = mover_robot()

    # Guardar posición actual del robot para la trayectoria
    trayectoria.append((int(robot_pos[0]), int(robot_pos[1])))
    if len(trayectoria) > 800:  # limitar el largo de la lista
        trayectoria.pop(0)

    # --- Dibujo ---
    screen.fill(BLACK)
    pygame.draw.circle(screen, YELLOW, (int(light_pos[0]), int(light_pos[1])), 15)  # fuente de luz

    # Dibujar trayectoria
    if len(trayectoria) > 1:
        pygame.draw.lines(screen, BLUE, False, trayectoria, 2)

    # Rotar y dibujar el carro
    rotated_car = pygame.transform.rotate(car_image, -math.degrees(robot_angle))
    rect = rotated_car.get_rect(center=(robot_pos[0], robot_pos[1]))
    screen.blit(rotated_car, rect.topleft)

    # --- Texto informativo ---
    text1 = font.render(f"Luz: {luz:.1f}    Velocidad: {vel:.2f}", True, WHITE)
    screen.blit(text1, (10, 8))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
