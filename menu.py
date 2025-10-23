import pygame
import os
import subprocess
import sys

# Inicializar pygame
pygame.init()

# --- Configuración de la ventana ---
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Menú de Vehículos Braitenberg")

# --- Colores ---
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (50, 50, 50)
BLUE = (100, 100, 255)
CYAN = (0, 200, 255)      
GREEN = (0, 150, 180)

# --- Fuente ---
font_title = pygame.font.SysFont("Arial", 40, bold=True)
font_button = pygame.font.SysFont("Arial", 28)

# --- Archivos de los vehículos ---
# DIRECCIÓN DE LA CARPETA DE LOS ARCHIVOS
ruta_base = r"C:\Users\User2023\Documents\VsCode\LAB7\Vehiculos"
vehiculos = {
    "Vehículo Amoroso": "amoroso.py",
    "Vehículo Explorador": "explorador.py",
    "Vehículo Agresivo": "agresivo.py",
    "Vehículo Miedoso": "miedoso.py",
    "Vehículo de Proximidad": "proximidad.py"
}

# --- Función para dibujar botones ---
def dibujar_boton(texto, x, y, w, h, color_normal, color_hover, mouse_pos):
    rect = pygame.Rect(x, y, w, h)
    color = color_hover if rect.collidepoint(mouse_pos) else color_normal
    pygame.draw.rect(screen, color, rect, border_radius=10)
    label = font_button.render(texto, True, WHITE)
    screen.blit(label, (x + (w - label.get_width()) // 2, y + (h - label.get_height()) // 2))
    return rect

# --- Función para ejecutar un vehículo ---
def ejecutar_vehiculo(nombre_archivo):
    ruta_script = os.path.join(ruta_base, nombre_archivo)
    if not os.path.exists(ruta_script):
        print(f"⚠️ No se encontró: {ruta_script}")
        return
    # Ejecutar en un nuevo proceso (independiente)
    subprocess.Popen([sys.executable, ruta_script])

# --- Bucle principal del menú ---
running = True
clock = pygame.time.Clock()

while running:
    mouse_pos = pygame.mouse.get_pos()
    screen.fill(GRAY)

    # Título
    title = font_title.render("Menú de Vehículos Braitenberg", True, CYAN)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 50))

    # Dibujar botones
    botones = []
    offset_y = 140
    for nombre, archivo in vehiculos.items():
        boton = dibujar_boton(nombre, WIDTH // 2 - 200, offset_y, 400, 60, GREEN, (0, 150, 255), mouse_pos)
        botones.append((boton, archivo))
        offset_y += 90

    # Eventos
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for boton, archivo in botones:
                if boton.collidepoint(mouse_pos):
                    ejecutar_vehiculo(archivo)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
