"""Edificios urbanos"""
from OpenGL.GL import *
from motor_grafico.primitivas import dibujar_cubo
from texturas.cargador import dibujar_cubo_texturizado
import config, random

class Edificio:
    def __init__(self, x, z, ancho, profundidad, altura, gestor_texturas=None):
        self.x, self.z = x, z
        self.ancho, self.profundidad, self.altura = ancho, profundidad, altura
        self.color = config.COLOR_EDIFICIO
        self.gestor_texturas = gestor_texturas
        self.ventanas = []
        num_pisos = int(altura / 2)
        for piso in range(1, num_pisos):
            for i in range(3):
                self.ventanas.append({
                    'x': -ancho/2 + (i + 1) * ancho / 4,
                    'y': piso * 2,
                    'z': profundidad/2
                })
    
    def renderizar(self):
        glPushMatrix()
        glTranslatef(self.x, self.altura/2, self.z)
        
        # Si hay gestor de texturas, usar textura
        if self.gestor_texturas:
            self.gestor_texturas.activar_textura('edificios.jpg')
            glColor3f(1.0, 1.0, 1.0)  # Blanco para no alterar textura
            dibujar_cubo_texturizado(self.ancho, self.altura, self.profundidad)
            self.gestor_texturas.desactivar_texturas()
        else:
            # Sin textura, usar color sólido
            glColor3f(*self.color)
            dibujar_cubo(self.ancho, self.altura, self.profundidad)
        
        # Dibujar ventanas
        glColor3f(*config.COLOR_VENTANA)
        for v in self.ventanas:
            glPushMatrix()
            glTranslatef(v['x'], v['y'] - self.altura/2, v['z'] + 0.01)
            dibujar_cubo(0.3, 0.4, 0.02)
            glPopMatrix()
        
        glPopMatrix()

class ConjuntoEdificios:
    def __init__(self, margen=15, gestor_texturas=None):
        self.edificios = []
        self.gestor_texturas = gestor_texturas
        for sx, sz in [(1, 1), (-1, 1), (1, -1), (-1, -1)]:
            for i in range(2):
                for j in range(2):
                    x = sx * (margen + i * 12 + 6)
                    z = sz * (margen + j * 12 + 6)
                    ed = Edificio(
                        x, z,
                        random.uniform(8, 12),
                        random.uniform(8, 12),
                        random.uniform(8, 20),
                        gestor_texturas=self.gestor_texturas
                    )
                    self.edificios.append(ed)
    
    def renderizar_todos(self):
        for edificio in self.edificios:
            edificio.renderizar()