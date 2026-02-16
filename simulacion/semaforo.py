"""Sistema de semáforos - PROFESIONAL con semáforos suspendidos"""
from OpenGL.GL import *
from motor_grafico.primitivas import dibujar_cubo, dibujar_cilindro, dibujar_esfera
from util.vectores import Vector3
import config
import math

class Semaforo:
    VERDE, AMARILLO, ROJO = 0, 1, 2
    
    def __init__(self, posicion, orientacion=0, id=0):
        """
        Semáforo suspendido con brazo horizontal.
        
        Args:
            posicion: Posición del POSTE (en el borde de la intersección)
            orientacion: Ángulo hacia donde APUNTA el semáforo (hacia el tráfico)
            id: ID único para identificación (0-3)
        """
        self.posicion = posicion 
        self.orientacion = orientacion
        self.id = id  
        self.estado = self.ROJO
        self.tiempo_restante = config.TIEMPO_SEMAFORO_ROJO
        self.tiempo_ciclo = {
            self.VERDE: config.TIEMPO_SEMAFORO_VERDE,
            self.AMARILLO: config.TIEMPO_SEMAFORO_AMARILLO,
            self.ROJO: config.TIEMPO_SEMAFORO_ROJO
        }
        
        self._calcular_posicion_luz()
        
    def _calcular_posicion_luz(self):
        """
        Calcula la posición real de la LUZ del semáforo.
        El brazo se extiende desde el borde hacia el centro de la avenida.
        """
        # Longitud del brazo horizontal
        LONGITUD_BRAZO = 7.0
        ALTURA_BRAZO = 6.5  
        
        # Convertir orientación a radianes
        rad = math.radians(self.orientacion)
        
        # Calcular offset del brazo
        offset_x = math.sin(rad) * LONGITUD_BRAZO
        offset_z = math.cos(rad) * LONGITUD_BRAZO
        
        # Posición efectiva de la luz (donde los vehículos deben mirar)
        self.posicion_luz = Vector3(
            self.posicion.x + offset_x,
            ALTURA_BRAZO,
            self.posicion.z + offset_z
        )
        
    def actualizar(self):
        self.tiempo_restante -= 1
        if self.tiempo_restante <= 0:
            if self.estado == self.VERDE:
                self.estado = self.AMARILLO
            elif self.estado == self.AMARILLO:
                self.estado = self.ROJO
            else:
                self.estado = self.VERDE
            self.tiempo_restante = self.tiempo_ciclo[self.estado]
    
    def renderizar(self):
        """Renderiza semáforo suspendido estilo real"""
        
        glPushMatrix()
        glTranslatef(self.posicion.x, self.posicion.y, self.posicion.z)
        glRotatef(self.orientacion, 0, 1, 0)
        
        if self.id in [0, 1]:  
            glRotatef(180, 0, 1, 0)

        # POSTE VERTICAL 
        glColor3f(0.15, 0.15, 0.15)
        
        glPushMatrix()
        glTranslatef(0, 0, 0) 
        dibujar_cilindro(0.15, 6.0, 12)  
        glPopMatrix()

        glPushMatrix()
        glTranslatef(0, 0.05, 0)
        glColor3f(0.25, 0.25, 0.25)
        dibujar_cubo(0.4, 0.1, 0.4)
        glPopMatrix()

        #BRAZO HORIZONTAL SUSPENDIDO

        # Color gris como la base para uniformidad
        glColor3f(0.25, 0.25, 0.25)
        
        glPushMatrix()
        glTranslatef(0, 6.0, 0)  
        glRotatef(90, 1, 0, 0)   
        dibujar_cilindro(0.1, 7.0, 12)  
        glPopMatrix()
        
        glColor3f(0.1, 0.1, 0.1)
        glPushMatrix()
        glTranslatef(0, 6.0, 3.5)  
        glRotatef(90, 1, 0, 0)
        dibujar_cilindro(0.02, 0.5, 8) 
        glPopMatrix()

        glPushMatrix()
        glTranslatef(0, 5.5, 7.0) 
        
        # Caja principal negra
        glColor3f(0.08, 0.08, 0.08)
        dibujar_cubo(0.45, 1.4, 0.35)
        
        # Visera superior (protección de lluvia/sol)
        glPushMatrix()
        glTranslatef(0, 0.75, 0)
        glColor3f(0.05, 0.05, 0.05)
        dibujar_cubo(0.5, 0.06, 0.42)
        glPopMatrix()
        
        # Marco trasero (detalle realista)
        glPushMatrix()
        glTranslatef(0, 0, -0.18)
        glColor3f(0.12, 0.12, 0.12)
        dibujar_cubo(0.48, 1.42, 0.02)
        glPopMatrix()
        
        glPopMatrix()

        glDisable(GL_LIGHTING)  # Deshabilitar iluminación para colores sólidos
        
        for y_offset, estado_luz in [
            (0.48, self.ROJO),      # Luz superior - ROJA
            (0.0, self.AMARILLO),   # Luz media - AMARILLA
            (-0.48, self.VERDE)     # Luz inferior - VERDE
        ]:
            glPushMatrix()
            glTranslatef(0.19, 5.5 + y_offset, 7.0) 

            # Determinar color según estado (brillante para encendido, oscuro para apagado)
            if self.estado == estado_luz:
                # LUZ ENCENDIDA - Color brillante
                if estado_luz == self.ROJO:
                    glColor3f(1.0, 0.0, 0.0)  # Rojo brillante
                elif estado_luz == self.AMARILLO:
                    glColor3f(1.0, 1.0, 0.0)  # Amarillo brillante
                else:
                    glColor3f(0.0, 1.0, 0.0)  # Verde brillante
            else:
                glColor3f(0.2, 0.2, 0.2)  

            dibujar_esfera(0.16, 16)  
            
            glPopMatrix()

        glEnable(GL_LIGHTING)

        glPopMatrix()

    def puede_pasar(self):
        """Retorna True si el semáforo está en VERDE"""
        return self.estado == self.VERDE
    
    def debe_prepararse(self):
        """Retorna True si el semáforo está en AMARILLO"""
        return self.estado == self.AMARILLO


class ControladorSemaforos:
    """Controlador sincronizado de semáforos para intersección"""

    FASE_NS_VERDE = 0
    FASE_NS_AMARILLO = 1
    FASE_EO_VERDE = 2
    FASE_EO_AMARILLO = 3

    def __init__(self):
        self.semaforos_ns = []  # Norte-Sur
        self.semaforos_eo = []  # Este-Oeste
        
        self.fase_actual = self.FASE_NS_VERDE
        self.tiempo_fase = config.TIEMPO_SEMAFORO_VERDE

    def agregar_semaforo_ns(self, sem):
        """Agrega semáforo que controla tráfico Norte-Sur"""
        self.semaforos_ns.append(sem)

    def agregar_semaforo_eo(self, sem):
        """Agrega semáforo que controla tráfico Este-Oeste"""
        self.semaforos_eo.append(sem)

    def actualizar(self):
        """Actualiza el ciclo de semáforos sincronizados"""
        if not self.semaforos_ns or not self.semaforos_eo:
            return

        self.tiempo_fase -= 1

        if self.tiempo_fase <= 0:
            self._cambiar_fase()

        self._aplicar_estados()

    def _cambiar_fase(self):
        """Cambia a la siguiente fase del ciclo"""
        if self.fase_actual == self.FASE_NS_VERDE:
            self.fase_actual = self.FASE_NS_AMARILLO
            self.tiempo_fase = config.TIEMPO_SEMAFORO_AMARILLO

        elif self.fase_actual == self.FASE_NS_AMARILLO:
            self.fase_actual = self.FASE_EO_VERDE
            self.tiempo_fase = config.TIEMPO_SEMAFORO_VERDE

        elif self.fase_actual == self.FASE_EO_VERDE:
            self.fase_actual = self.FASE_EO_AMARILLO
            self.tiempo_fase = config.TIEMPO_SEMAFORO_AMARILLO

        elif self.fase_actual == self.FASE_EO_AMARILLO:
            self.fase_actual = self.FASE_NS_VERDE
            self.tiempo_fase = config.TIEMPO_SEMAFORO_VERDE

    def _aplicar_estados(self):
        """Aplica el estado correcto a cada grupo de semáforos"""
        if self.fase_actual == self.FASE_NS_VERDE:
            for s in self.semaforos_ns:
                s.estado = Semaforo.VERDE
            for s in self.semaforos_eo:
                s.estado = Semaforo.ROJO

        elif self.fase_actual == self.FASE_NS_AMARILLO:
            for s in self.semaforos_ns:
                s.estado = Semaforo.AMARILLO
            for s in self.semaforos_eo:
                s.estado = Semaforo.ROJO

        elif self.fase_actual == self.FASE_EO_VERDE:
            for s in self.semaforos_ns:
                s.estado = Semaforo.ROJO
            for s in self.semaforos_eo:
                s.estado = Semaforo.VERDE

        elif self.fase_actual == self.FASE_EO_AMARILLO:
            for s in self.semaforos_ns:
                s.estado = Semaforo.ROJO
            for s in self.semaforos_eo:
                s.estado = Semaforo.AMARILLO

    def renderizar_todos(self):
        """Renderiza todos los semáforos"""
        for sem in self.semaforos_ns + self.semaforos_eo:
            sem.renderizar()