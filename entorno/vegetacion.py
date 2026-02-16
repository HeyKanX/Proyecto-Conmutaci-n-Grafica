"""Vegetación y mobiliario urbano (árboles, postes de luz)"""
from OpenGL.GL import *
from motor_grafico.primitivas import dibujar_cilindro, dibujar_cono, dibujar_esfera, dibujar_rama
import config
import random

class Arbol:
    def __init__(self, x, z):
        self.x = x
        self.z = z
        self.altura_tronco = random.uniform(2.0, 2.8)
        self.radio_tronco = random.uniform(0.12, 0.18)
        self.altura_copa = random.uniform(3.0, 4.0)  
        self.radio_copa = random.uniform(1.0, 1.5) 
        
        # Variación de colores para realismo
        variacion = config.VARIACION_COLOR
        self.color_tronco = (
            config.COLOR_ARBOL_TRONCO[0] + random.uniform(-variacion, variacion),
            config.COLOR_ARBOL_TRONCO[1] + random.uniform(-variacion, variacion),
            config.COLOR_ARBOL_TRONCO[2] + random.uniform(-variacion, variacion)
        )
        self.color_copa = (
            config.COLOR_ARBOL_COPA[0] + random.uniform(-variacion, variacion),
            config.COLOR_ARBOL_COPA[1] + random.uniform(-variacion, variacion),
            config.COLOR_ARBOL_COPA[2] + random.uniform(-variacion, variacion)
        )
        
        # Ramas simples
        self.ramas = []
        for _ in range(config.NUM_RAMAS_ARBOL):
            altura_rama = random.uniform(0.5, self.altura_tronco - 0.5)
            self.ramas.append((altura_rama, random.uniform(0.05, 0.08), random.uniform(0.3, 0.6)))
    
    def renderizar(self):
        glPushMatrix()
        glTranslatef(self.x, 0.01, self.z)
        
        # Configurar material para brillo
        glMaterialf(GL_FRONT, GL_SHININESS, config.BRILLO_ARBOL)
        
        # Tronco con más segmentos
        glColor3f(*self.color_tronco)
        dibujar_cilindro(self.radio_tronco, self.altura_tronco, config.SEGMENTOS_ARBOL_TRONCO)
        
        # Ramas
        for altura, radio, longitud in self.ramas:
            glPushMatrix()
            glTranslatef(0, altura, 0)
            glColor3f(*self.color_tronco)
            dibujar_rama(radio, longitud, 12)
            glPopMatrix()
        
        glPushMatrix()
        glTranslatef(0, self.altura_tronco, 0)  
        glRotatef(random.uniform(0, 360), 0, 1, 0)  
        glColor3f(*self.color_copa)
        dibujar_cono(self.radio_copa, self.altura_copa, config.SEGMENTOS_ARBOL_COPA)
        glPopMatrix()
        
        glPopMatrix()


class PosteLuz:
    def __init__(self, x, z, orientacion=0):
        self.x = x
        self.z = z
        self.orientacion = orientacion
        self.altura = 5.0
        self.radio_poste = 0.08
        
        # Variación de colores
        variacion = config.VARIACION_COLOR
        self.color_poste = (
            config.COLOR_POSTE[0] + random.uniform(-variacion, variacion),
            config.COLOR_POSTE[1] + random.uniform(-variacion, variacion),
            config.COLOR_POSTE[2] + random.uniform(-variacion, variacion)
        )
        self.color_luz = (
            min(1.0, config.COLOR_LUZ_POSTE[0] * config.GLOW_LUZ_POSTE),
            min(1.0, config.COLOR_LUZ_POSTE[1] * config.GLOW_LUZ_POSTE),
            min(1.0, config.COLOR_LUZ_POSTE[2] * config.GLOW_LUZ_POSTE)
        )
    
    def renderizar(self):
        glPushMatrix()
        glTranslatef(self.x, 0.01, self.z)
        
        # Configurar material para brillo metálico
        glMaterialf(GL_FRONT, GL_SHININESS, config.BRILLO_POSTE)
        
        # Poste con más segmentos
        glColor3f(*self.color_poste)
        dibujar_cilindro(self.radio_poste, self.altura, config.SEGMENTOS_POSTE)
        
        # Brazo horizontal
        glPushMatrix()
        glTranslatef(0, self.altura - 0.3, 0)
        glRotatef(self.orientacion, 0, 1, 0)
        glRotatef(-30, 0, 0, 1)
        glColor3f(*self.color_poste)
        dibujar_cilindro(0.06, 1.0, config.SEGMENTOS_POSTE)
        
        # Lámpara con glow
        glPushMatrix()
        glTranslatef(0, 1.0, 0)
        glColor3f(*self.color_luz)
        dibujar_esfera(0.18, config.SEGMENTOS_POSTE)
        glPopMatrix()
        
        glPopMatrix()
        
        glPopMatrix()


class DecoracionUrbana:
    """Gestiona todos los árboles y postes de luz"""
    def __init__(self, longitud_avenida, ancho_vereda):
        self.arboles = []
        self.postes = []
        self.longitud = longitud_avenida
        self.ancho_vereda = ancho_vereda
        self._generar_decoracion()
    
    def _generar_decoracion(self):
        """Genera árboles y postes SOLO en las 4 esquinas de veredas"""
        ancho_carriles = config.ANCHO_CARRIL * config.NUM_CARRILES_POR_DIRECCION * 2
        offset_vereda_centro = ancho_carriles / 2 + self.ancho_vereda / 2
        limite_interseccion = ancho_carriles / 2
        
        # ESQUINA NOROESTE
        self._generar_esquina(
            x_base=-offset_vereda_centro,
            z_inicio=-self.longitud,
            z_fin=-limite_interseccion - 5, 
            orientacion_poste=90
        )
        
        # ESQUINA NORESTE
        self._generar_esquina(
            x_base=offset_vereda_centro,
            z_inicio=-self.longitud,
            z_fin=-limite_interseccion - 5,
            orientacion_poste=270
        )
        
        # ESQUINA SUROESTE
        self._generar_esquina(
            x_base=-offset_vereda_centro,
            z_inicio=limite_interseccion + 5,
            z_fin=self.longitud,
            orientacion_poste=90
        )
        
        # ESQUINA SURESTE
        self._generar_esquina(
            x_base=offset_vereda_centro,
            z_inicio=limite_interseccion + 5,
            z_fin=self.longitud,
            orientacion_poste=270
        )
    
    def _generar_esquina(self, x_base, z_inicio, z_fin, orientacion_poste):
        """Genera árboles y postes en una esquina específica"""
        # Árboles
        z = z_inicio + 6
        while z < z_fin - 6:
            offset_x = random.uniform(-0.2, 0.2)
            self.arboles.append(Arbol(x_base + offset_x, z))
            z += config.DISTANCIA_ENTRE_ARBOLES
        
        # Postes de luz (en el borde de la vereda, cerca de la calle)
        ancho_carriles = config.ANCHO_CARRIL * config.NUM_CARRILES_POR_DIRECCION * 2
        x_poste = (ancho_carriles / 2 + 0.5) * (-1 if x_base < 0 else 1)
        
        z = z_inicio + 10
        while z < z_fin - 10:
            self.postes.append(PosteLuz(x_poste, z, orientacion_poste))
            z += config.DISTANCIA_ENTRE_POSTES
    
    def renderizar_todos(self):
        """Renderiza todos los árboles y postes"""
        for arbol in self.arboles:
            arbol.renderizar()
        
        for poste in self.postes:
            poste.renderizar()


# Alias para compatibilidad
ConjuntoVegetacion = DecoracionUrbana