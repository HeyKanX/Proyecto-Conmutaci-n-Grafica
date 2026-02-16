"""Clase Intersección"""
from OpenGL.GL import *
from motor_grafico.primitivas import dibujar_plano, dibujar_linea, dibujar_cubo
from texturas.cargador import dibujar_plano_texturizado
from util.vectores import Vector3
from simulacion.carril import Carril
import config

class Interseccion:
    def __init__(self, gestor_texturas=None):
        self.gestor_texturas = gestor_texturas
        self.tam_interseccion = config.ANCHO_CARRIL * config.NUM_CARRILES_POR_DIRECCION * 2
        self.longitud_avenida = config.LONGITUD_AVENIDA
        self.carriles = []
        self._crear_carriles()
        
    def _crear_carriles(self):
        ac, nc = config.ANCHO_CARRIL, config.NUM_CARRILES_POR_DIRECCION
        
        # AVENIDA NORTE - SUR 
        for i in range(nc):
            offset = -ac * (nc - 0.5) + ac * i
            self.carriles.append(
                Carril(
                    Vector3(offset, 0, -self.longitud_avenida),
                    Carril.DIRECCION_NORTE,
                    semaforo_id=2
                )
            )
            offset = ac * (nc - 0.5) - ac * i
            self.carriles.append(
                Carril(
                    Vector3(offset, 0, self.longitud_avenida),
                    Carril.DIRECCION_SUR,
                    semaforo_id=3
                )
            )
        
        # AVENIDA ESTE - OESTE
        for i in range(nc):
            offset = -ac * (nc - 0.5) + ac * i
            self.carriles.append(
                Carril(
                    Vector3(-self.longitud_avenida, 0, offset),
                    Carril.DIRECCION_ESTE,
                    semaforo_id=0
                )
            )
            offset = ac * (nc - 0.5) - ac * i
            self.carriles.append(
                Carril(
                    Vector3(self.longitud_avenida, 0, offset),
                    Carril.DIRECCION_OESTE,
                    semaforo_id=1
                )
            )
    
    def renderizar(self):
        # Dibujar veredas primero
        self._dibujar_veredas()
        
        # Dibujar asfalto encima
        self._dibujar_asfalto()
        
        # Dibujar líneas del carril
        glDisable(GL_LIGHTING)
        self._dibujar_lineas_carril()
        
        # Dibujar pasos peatonales
        self._dibujar_pasos_peatonales()
        glEnable(GL_LIGHTING)
    
    def _dibujar_asfalto(self):
        """Dibuja el asfalto con textura en las zonas de las avenidas"""
        glDisable(GL_CULL_FACE)
        glDisable(GL_LIGHTING)
        
        # Ancho total de cada avenida
        ancho_avenida = config.ANCHO_CARRIL * config.NUM_CARRILES_POR_DIRECCION * 2
        
        # Si hay gestor de texturas, activar textura
        if self.gestor_texturas:
            self.gestor_texturas.activar_textura('asfalto.jpg')
            glColor3f(1.0, 1.0, 1.0)  # Blanco para no alterar textura
        else:
            glColor3f(0.3, 0.3, 0.3)  # Gris oscuro sin textura
        
        # Calcular repeticiones de textura
        repeticiones = self.longitud_avenida / 10  # Ajusta este valor para más/menos repetición
        
        # AVENIDA VERTICAL (Norte-Sur)
        if self.gestor_texturas:
            dibujar_plano_texturizado(
                -ancho_avenida/2, -self.longitud_avenida,
                ancho_avenida/2, self.longitud_avenida,
                0.005, 2, repeticiones
            )
        else:
            glBegin(GL_QUADS)
            glVertex3f(-ancho_avenida/2, 0.005, -self.longitud_avenida)
            glVertex3f(ancho_avenida/2, 0.005, -self.longitud_avenida)
            glVertex3f(ancho_avenida/2, 0.005, self.longitud_avenida)
            glVertex3f(-ancho_avenida/2, 0.005, self.longitud_avenida)
            glEnd()
        
        # AVENIDA HORIZONTAL (Este-Oeste)
        if self.gestor_texturas:
            dibujar_plano_texturizado(
                -self.longitud_avenida, -ancho_avenida/2,
                self.longitud_avenida, ancho_avenida/2,
                0.005, repeticiones, 2
            )
        else:
            glBegin(GL_QUADS)
            glVertex3f(-self.longitud_avenida, 0.005, -ancho_avenida/2)
            glVertex3f(self.longitud_avenida, 0.005, -ancho_avenida/2)
            glVertex3f(self.longitud_avenida, 0.005, ancho_avenida/2)
            glVertex3f(-self.longitud_avenida, 0.005, ancho_avenida/2)
            glEnd()
        
        # Desactivar texturas
        if self.gestor_texturas:
            self.gestor_texturas.desactivar_texturas()
        
        glEnable(GL_CULL_FACE)
    
    def _dibujar_veredas(self):
        """Dibuja veredas GRANDES como manzanas completas (base para edificios)"""
        glDisable(GL_CULL_FACE)
        glDisable(GL_LIGHTING)
        glColor3f(*config.COLOR_VEREDA)
        
        ancho_carriles = config.ANCHO_CARRIL * config.NUM_CARRILES_POR_DIRECCION * 2
        borde_vereda = ancho_carriles / 2
        
        # MANZANA NOROESTE (arriba-izquierda)
        glBegin(GL_QUADS)
        glVertex3f(-self.longitud_avenida, 0.01, -self.longitud_avenida)
        glVertex3f(-borde_vereda, 0.01, -self.longitud_avenida)
        glVertex3f(-borde_vereda, 0.01, -borde_vereda)
        glVertex3f(-self.longitud_avenida, 0.01, -borde_vereda)
        glEnd()
        
        # MANZANA NORESTE (arriba-derecha)
        glBegin(GL_QUADS)
        glVertex3f(borde_vereda, 0.01, -self.longitud_avenida)
        glVertex3f(self.longitud_avenida, 0.01, -self.longitud_avenida)
        glVertex3f(self.longitud_avenida, 0.01, -borde_vereda)
        glVertex3f(borde_vereda, 0.01, -borde_vereda)
        glEnd()
        
        # MANZANA SUROESTE (abajo-izquierda)
        glBegin(GL_QUADS)
        glVertex3f(-self.longitud_avenida, 0.01, borde_vereda)
        glVertex3f(-borde_vereda, 0.01, borde_vereda)
        glVertex3f(-borde_vereda, 0.01, self.longitud_avenida)
        glVertex3f(-self.longitud_avenida, 0.01, self.longitud_avenida)
        glEnd()
        
        # MANZANA SURESTE (abajo-derecha)
        glBegin(GL_QUADS)
        glVertex3f(borde_vereda, 0.01, borde_vereda)
        glVertex3f(self.longitud_avenida, 0.01, borde_vereda)
        glVertex3f(self.longitud_avenida, 0.01, self.longitud_avenida)
        glVertex3f(borde_vereda, 0.01, self.longitud_avenida)
        glEnd()
        
        glEnable(GL_CULL_FACE)
    
    def _dibujar_lineas_carril(self):
        glColor3f(*config.COLOR_LINEA_BLANCA)
        ac, nc, lon = config.ANCHO_CARRIL, config.NUM_CARRILES_POR_DIRECCION, self.longitud_avenida
        for i in range(1, nc * 2):
            x = -ac * nc + ac * i
            for z in range(-int(lon), int(lon), 4):
                if abs(z) > self.tam_interseccion/2:
                    dibujar_linea(x, 0.02, z, x, 0.02, z + 2)
        for i in range(1, nc * 2):
            z = -ac * nc + ac * i
            for x in range(-int(lon), int(lon), 4):
                if abs(x) > self.tam_interseccion/2:
                    dibujar_linea(x, 0.02, z, x + 2, 0.02, z)
        glColor3f(*config.COLOR_LINEA_AMARILLA)
        dibujar_linea(0, 0.02, -lon, 0, 0.02, lon, 3.0)
        dibujar_linea(-lon, 0.02, 0, lon, 0.02, 0, 3.0)
    
    def _dibujar_pasos_peatonales(self):
        glColor3f(0.9, 0.9, 0.9)
        dist = self.tam_interseccion / 2 + 2
        for x, z, rot in [(0, dist, 0), (0, -dist, 0), (dist, 0, 90), (-dist, 0, 90)]:
            glPushMatrix()
            glTranslatef(x, 0.03, z)
            glRotatef(rot, 0, 1, 0)
            for i in range(-3, 4):
                glPushMatrix()
                glTranslatef(i * 0.8, 0, 0)
                dibujar_cubo(0.5, 0.01, 3.0)
                glPopMatrix()
            glPopMatrix()
    
    def obtener_carriles(self):
        return self.carriles