"""Primitivas geométricas para OpenGL"""
from OpenGL.GL import *
from OpenGL.GLU import *
import math
import random

def dibujar_cubo(ancho, alto, profundidad):
    w, h, d = ancho/2, alto/2, profundidad/2
    glBegin(GL_QUADS)
    # Frente
    glNormal3f(0, 0, 1)
    glVertex3f(-w, -h, d); glVertex3f(w, -h, d); glVertex3f(w, h, d); glVertex3f(-w, h, d)
    # Atrás
    glNormal3f(0, 0, -1)
    glVertex3f(-w, -h, -d); glVertex3f(-w, h, -d); glVertex3f(w, h, -d); glVertex3f(w, -h, -d)
    # Arriba
    glNormal3f(0, 1, 0)
    glVertex3f(-w, h, -d); glVertex3f(-w, h, d); glVertex3f(w, h, d); glVertex3f(w, h, -d)
    # Abajo
    glNormal3f(0, -1, 0)
    glVertex3f(-w, -h, -d); glVertex3f(w, -h, -d); glVertex3f(w, -h, d); glVertex3f(-w, -h, d)
    # Derecha
    glNormal3f(1, 0, 0)
    glVertex3f(w, -h, -d); glVertex3f(w, h, -d); glVertex3f(w, h, d); glVertex3f(w, -h, d)
    # Izquierda
    glNormal3f(-1, 0, 0)
    glVertex3f(-w, -h, -d); glVertex3f(-w, -h, d); glVertex3f(-w, h, d); glVertex3f(-w, h, -d)
    glEnd()

def dibujar_cilindro(radio, altura, segmentos=20):
    # Cuerpo del cilindro
    glBegin(GL_QUAD_STRIP)
    for i in range(segmentos + 1):
        angulo = 2 * math.pi * i / segmentos
        x = radio * math.cos(angulo)
        z = radio * math.sin(angulo)
        glNormal3f(x/radio, 0, z/radio)
        glVertex3f(x, 0, z)
        glVertex3f(x, altura, z)
    glEnd()
    
    # Tapa inferior
    glBegin(GL_TRIANGLE_FAN)
    glNormal3f(0, -1, 0)
    glVertex3f(0, 0, 0)
    for i in range(segmentos + 1):
        angulo = 2 * math.pi * i / segmentos
        x = radio * math.cos(angulo)
        z = radio * math.sin(angulo)
        glVertex3f(x, 0, z)
    glEnd()
    
    # Tapa superior
    glBegin(GL_TRIANGLE_FAN)
    glNormal3f(0, 1, 0)
    glVertex3f(0, altura, 0)
    for i in range(segmentos + 1):
        angulo = 2 * math.pi * i / segmentos
        x = radio * math.cos(angulo)
        z = radio * math.sin(angulo)
        glVertex3f(x, altura, z)
    glEnd()

def dibujar_esfera(radio, segmentos=20):
    """Función para esferas usando GLU"""
    quad = gluNewQuadric()
    gluQuadricNormals(quad, GLU_SMOOTH)
    gluSphere(quad, radio, segmentos, segmentos)
    gluDeleteQuadric(quad)

def dibujar_cono(radio_base, altura, segmentos=16):
    """Dibuja un cono BIEN FORMADO para copas de árboles, con base cerrada"""
    # Cuerpo del cono 
    glBegin(GL_TRIANGLE_STRIP)
    for i in range(segmentos + 1):
        angulo = 2 * math.pi * i / segmentos
        x = radio_base * math.cos(angulo)
        z = radio_base * math.sin(angulo)
        
        # Normal para iluminación suave
        nx = x / radio_base
        nz = z / radio_base
        glNormal3f(nx, 0.3, nz)
        
        # Vértice en la base
        glVertex3f(x, 0, z)
        # Vértice en la punta
        glVertex3f(0, altura, 0)
    glEnd()
    
    # Base del cono
    glBegin(GL_TRIANGLE_FAN)
    glNormal3f(0, -1, 0)  
    glVertex3f(0, 0, 0)  
    for i in range(segmentos + 1):
        angulo = 2 * math.pi * i / segmentos
        x = radio_base * math.cos(angulo)
        z = radio_base * math.sin(angulo)
        glVertex3f(x, 0, z)
    glEnd()

def dibujar_plano(ancho, profundidad, divisiones=10):
    """Dibuja un plano horizontal en y=0"""
    w, d = ancho/2, profundidad/2
    paso_x = ancho / divisiones
    paso_z = profundidad / divisiones
    
    glBegin(GL_QUADS)
    for i in range(divisiones):
        for j in range(divisiones):
            x1 = -w + i * paso_x
            x2 = -w + (i + 1) * paso_x
            z1 = -d + j * paso_z
            z2 = -d + (j + 1) * paso_z
            
            # Normal hacia arriba
            glNormal3f(0, 1, 0)
            
            # Vértices en y=0
            glVertex3f(x1, 0, z1)
            glVertex3f(x2, 0, z1)
            glVertex3f(x2, 0, z2)
            glVertex3f(x1, 0, z2)
    glEnd()

def dibujar_linea(x1, y1, z1, x2, y2, z2, grosor=2.0):
    glLineWidth(grosor)
    glBegin(GL_LINES)
    glVertex3f(x1, y1, z1)
    glVertex3f(x2, y2, z2)
    glEnd()
    glLineWidth(1.0)

def dibujar_rama(radio, longitud, segmentos=12):
    """Dibuja una rama simple como cilindro inclinado"""
    glPushMatrix()
    glRotatef(random.uniform(-20, 20), 0, 0, 1)  
    dibujar_cilindro(radio, longitud, segmentos)
    glPopMatrix()