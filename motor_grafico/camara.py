"""Sistema de cámara 3D"""
from OpenGL.GL import *
from OpenGL.GLU import *
import math
from util.vectores import Vector3

class Camara:
    MODO_AEREA = 0
    MODO_ORBITAL = 1
    MODO_PRIMERA_PERSONA = 2
    MODO_SEGUIMIENTO = 3
    
    def __init__(self):

        self.posicion = Vector3(0, 30, 40)
        self.objetivo = Vector3(0, 0, 0)

        self.modo = self.MODO_ORBITAL

        # ORBITAL
        self.yaw = 45
        self.pitch = 35
        self.distancia = 40

        # Movimiento libre
        self.velocidad_mov = 0.5

        # Mouse
        self.sensibilidad = 0.2

        self.min_dist = 10
        self.max_dist = 120


    def configurar(self, ancho, alto):
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(60, ancho / alto, 0.1, 500.0)
        glMatrixMode(GL_MODELVIEW)


    def procesar_mouse_mov(self, dx, dy):
        if self.modo != self.MODO_ORBITAL:
            return

        self.yaw += dx * self.sensibilidad
        self.pitch -= dy * self.sensibilidad

        self.pitch = max(10, min(85, self.pitch))


    def procesar_mouse_rueda(self, delta):
        self.distancia -= delta * 2
        self.distancia = max(self.min_dist, min(self.max_dist, self.distancia))


    def mover_libre(self, teclas):

        if self.modo != self.MODO_ORBITAL:
            return

        # DIRECCION REAL CAMARA → OBJETIVO
        yaw_rad = math.radians(self.yaw)
        pitch_rad = math.radians(self.pitch)

        cam_x = math.cos(pitch_rad) * math.cos(yaw_rad)
        cam_z = math.cos(pitch_rad) * math.sin(yaw_rad)

        forward = Vector3(cam_x, 0, cam_z)

        # Normalizar
        mag = math.sqrt(forward.x**2 + forward.z**2)
        if mag != 0:
            forward.x /= mag
            forward.z /= mag

        # Vector derecha real
        right = Vector3(forward.z, 0, -forward.x)

        # MOVIMIENTO
        if teclas["w"]:
            self.objetivo.x -= forward.x * self.velocidad_mov
            self.objetivo.z -= forward.z * self.velocidad_mov

        if teclas["s"]:
            self.objetivo.x += forward.x * self.velocidad_mov
            self.objetivo.z += forward.z * self.velocidad_mov

        if teclas["a"]:
            self.objetivo.x -= right.x * self.velocidad_mov
            self.objetivo.z -= right.z * self.velocidad_mov

        if teclas["d"]:
            self.objetivo.x += right.x * self.velocidad_mov
            self.objetivo.z += right.z * self.velocidad_mov


    def actualizar(self):

        glLoadIdentity()

        if self.modo == self.MODO_AEREA:
            gluLookAt(0, 35, 0.1, 0, 0, 0, 0, 0, -1)
            return

        # ORBITAL CONTROLADO 
        yaw_rad = math.radians(self.yaw)
        pitch_rad = math.radians(self.pitch)

        x = self.objetivo.x + self.distancia * math.cos(pitch_rad) * math.cos(yaw_rad)
        y = self.objetivo.y + self.distancia * math.sin(pitch_rad)
        z = self.objetivo.z + self.distancia * math.cos(pitch_rad) * math.sin(yaw_rad)

        gluLookAt(
            x, y, z,
            self.objetivo.x, self.objetivo.y, self.objetivo.z,
            0, 1, 0
        )


    def cambiar_modo(self, nuevo_modo):
        self.modo = nuevo_modo


    def siguiente_modo(self):
        self.modo = (self.modo + 1) % 3
