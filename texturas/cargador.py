"""Cargador de texturas para edificios"""
from OpenGL.GL import *
from OpenGL.GLU import *
import pygame
import os

class GestorTexturas:
    """Gestor de texturas para edificios"""
    
    def __init__(self):
        self.texturas = {}
        self.ruta_base = os.path.join(os.path.dirname(__file__), 'recursos')
        
    def cargar_textura(self, nombre_archivo, nombre_id=None):
        """Carga una textura desde un archivo"""
        if nombre_id is None:
            nombre_id = nombre_archivo
            
        if nombre_id in self.texturas:
            return self.texturas[nombre_id]
        
        ruta_completa = os.path.join(self.ruta_base, nombre_archivo)
        
        try:
            imagen = pygame.image.load(ruta_completa)
            imagen = imagen.convert()
            ancho, alto = imagen.get_size()
            
            try:
                datos_imagen = pygame.image.tostring(imagen, "RGBA", True)
                formato = GL_RGBA
            except:
                datos_imagen = pygame.image.tostring(imagen, "RGB", True)
                formato = GL_RGB
            
            id_textura = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, id_textura)
            
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
            
            glTexImage2D(GL_TEXTURE_2D, 0, formato, ancho, alto, 0, 
                        formato, GL_UNSIGNED_BYTE, datos_imagen)
            
            self.texturas[nombre_id] = id_textura
            print(f"✓ Textura cargada: {nombre_archivo}")
            return id_textura
            
        except Exception as e:
            print(f"✗ Error al cargar textura {nombre_archivo}: {e}")
            return self._crear_textura_default()
    
    def _crear_textura_default(self):
        """Crea una textura por defecto"""
        if 'default' in self.texturas:
            return self.texturas['default']
            
        id_textura = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, id_textura)
        datos = bytes([200, 200, 200] * 4)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, 2, 2, 0, 
                    GL_RGB, GL_UNSIGNED_BYTE, datos)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        self.texturas['default'] = id_textura
        return id_textura
    
    def activar_textura(self, nombre_id):
        """Activa una textura"""
        id_textura = self.texturas.get(nombre_id, self.texturas.get('default'))
        if id_textura:
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, id_textura)
    
    def desactivar_texturas(self):
        """Desactiva texturas"""
        glDisable(GL_TEXTURE_2D)


def dibujar_cubo_texturizado(ancho, alto, profundidad):
    """Dibuja un cubo con texturas"""
    w, h, d = ancho/2, alto/2, profundidad/2
    
    glBegin(GL_QUADS)
    
    # Frente
    glNormal3f(0, 0, 1)
    glTexCoord2f(0, 0); glVertex3f(-w, -h, d)
    glTexCoord2f(1, 0); glVertex3f(w, -h, d)
    glTexCoord2f(1, 1); glVertex3f(w, h, d)
    glTexCoord2f(0, 1); glVertex3f(-w, h, d)
    
    # Atrás
    glNormal3f(0, 0, -1)
    glTexCoord2f(1, 0); glVertex3f(-w, -h, -d)
    glTexCoord2f(1, 1); glVertex3f(-w, h, -d)
    glTexCoord2f(0, 1); glVertex3f(w, h, -d)
    glTexCoord2f(0, 0); glVertex3f(w, -h, -d)
    
    # Arriba
    glNormal3f(0, 1, 0)
    glTexCoord2f(0, 1); glVertex3f(-w, h, -d)
    glTexCoord2f(0, 0); glVertex3f(-w, h, d)
    glTexCoord2f(1, 0); glVertex3f(w, h, d)
    glTexCoord2f(1, 1); glVertex3f(w, h, -d)
    
    # Abajo
    glNormal3f(0, -1, 0)
    glTexCoord2f(1, 1); glVertex3f(-w, -h, -d)
    glTexCoord2f(0, 1); glVertex3f(w, -h, -d)
    glTexCoord2f(0, 0); glVertex3f(w, -h, d)
    glTexCoord2f(1, 0); glVertex3f(-w, -h, d)
    
    # Derecha
    glNormal3f(1, 0, 0)
    glTexCoord2f(1, 0); glVertex3f(w, -h, -d)
    glTexCoord2f(1, 1); glVertex3f(w, h, -d)
    glTexCoord2f(0, 1); glVertex3f(w, h, d)
    glTexCoord2f(0, 0); glVertex3f(w, -h, d)
    
    # Izquierda
    glNormal3f(-1, 0, 0)
    glTexCoord2f(0, 0); glVertex3f(-w, -h, -d)
    glTexCoord2f(1, 0); glVertex3f(-w, -h, d)
    glTexCoord2f(1, 1); glVertex3f(-w, h, d)
    glTexCoord2f(0, 1); glVertex3f(-w, h, -d)
    
    glEnd()

def dibujar_plano_texturizado(x1, z1, x2, z2, y, repeticiones_u=1, repeticiones_v=1):
    """
    Dibuja un plano horizontal texturizado
    
    Args:
        x1, z1: Esquina inferior izquierda
        x2, z2: Esquina superior derecha
        y: Altura del plano
        repeticiones_u: Repeticiones en horizontal
        repeticiones_v: Repeticiones en vertical
    """
    glBegin(GL_QUADS)
    glNormal3f(0, 1, 0)
    
    glTexCoord2f(0, 0)
    glVertex3f(x1, y, z1)
    
    glTexCoord2f(repeticiones_u, 0)
    glVertex3f(x2, y, z1)
    
    glTexCoord2f(repeticiones_u, repeticiones_v)
    glVertex3f(x2, y, z2)
    
    glTexCoord2f(0, repeticiones_v)
    glVertex3f(x1, y, z2)
    
    glEnd()