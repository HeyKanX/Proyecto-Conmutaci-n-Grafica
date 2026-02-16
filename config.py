"""
Configuración global del simulador de tráfico
Intersección: Av. Los Héroes con Av. San Juan
"""

# Información de la intersección real
INTERSECCION_NOMBRE = "Av. Los Héroes con Av. San Juan"
INTERSECCION_UBICACION = "Zona crítica de accidentes"

# Configuración de ventana
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
WINDOW_TITLE = f"Simulador 3D - {INTERSECCION_NOMBRE}"

# Configuración de simulación
FPS = 60
VELOCIDAD_SIMULACION = 1.0  # Factor de velocidad (1.0 = tiempo real)

# Configuración de tráfico (basado en la intersección real)
# Av. Los Héroes es una avenida principal, tiende a tener más tráfico
DENSIDAD_TRAFICO = 0.6  # Tráfico moderado-alto
PROBABILIDAD_ACCIDENTE = 0.025  # Intersección de alto riesgo
TIEMPO_SEMAFORO_VERDE = 400  # frames (3 segundos a 60 FPS)
TIEMPO_SEMAFORO_AMARILLO = 60  # frames (1 segundo)
TIEMPO_SEMAFORO_ROJO = 400  # frames (3 segundos)

# Configuración de vehículos
VELOCIDAD_MAXIMA = 0.3
VELOCIDAD_MINIMA = 0.05
DISTANCIA_SEGURIDAD = 2.0
ACELERACION_NORMAL = 0.01
ACELERACION_ARRANQUE = 0.03

# Configuración de intersección 
ANCHO_CARRIL = 1.5
NUM_CARRILES_POR_DIRECCION = 3
LONGITUD_AVENIDA = 50.0

# Colores
COLOR_ASFALTO = (0.2, 0.2, 0.2)
COLOR_LINEA_BLANCA = (0.9, 0.9, 0.9)
COLOR_LINEA_AMARILLA = (1.0, 1.0, 0.0)
COLOR_EDIFICIO = (0.6, 0.6, 0.6)
COLOR_VENTANA = (0.3, 0.5, 0.7)

# Colores de vehículos variados
COLORES_VEHICULOS = [
    (1.0, 0.0, 0.0),  # Rojo
    (0.0, 0.0, 1.0),  # Azul
    (0.0, 1.0, 0.0),  # Verde
    (1.0, 1.0, 0.0),  # Amarillo
    (1.0, 0.5, 0.0),  # Naranja
    (0.5, 0.0, 0.5),  # Púrpura
    (0.0, 1.0, 1.0),  # Cian
    (1.0, 1.0, 1.0),  # Blanco
    (0.3, 0.3, 0.3),  # Gris oscuro
    (0.8, 0.8, 0.8),  # Gris claro
]

ZONA_INTERSECCION = 9
DIST_FRENADO = 18
DIST_STOP_LINE = 3
LIMITE_CARRIL = LONGITUD_AVENIDA

# Configuración de veredas y decoración
ANCHO_VEREDA = 3.0
COLOR_VEREDA = (0.75, 0.75, 0.75)  # Gris claro
COLOR_ARBOL_TRONCO = (0.4, 0.25, 0.1)  # Marrón
COLOR_ARBOL_COPA = (0.15, 0.6, 0.15)  # Verde
COLOR_POSTE = (0.25, 0.25, 0.25)  # Gris oscuro
COLOR_LUZ_POSTE = (1.0, 0.95, 0.7)  # Amarillo claro

DISTANCIA_ENTRE_ARBOLES = 12.0 
DISTANCIA_ENTRE_POSTES = 18.0 

SEGMENTOS_ARBOL_TRONCO = 32  
SEGMENTOS_ARBOL_COPA = 32    
SEGMENTOS_POSTE = 16         
BRILLO_ARBOL = 10.0          
BRILLO_POSTE = 50.0          
VARIACION_COLOR = 0.1        
NUM_RAMAS_ARBOL = 3          
GLOW_LUZ_POSTE = 1.2         
