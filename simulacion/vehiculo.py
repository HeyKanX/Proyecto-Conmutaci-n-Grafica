"""Clase Vehículo"""
from OpenGL.GL import *
from motor_grafico.primitivas import dibujar_cubo, dibujar_cilindro
from util.vectores import Vector3
from util.colisiones import ColisionAABB
import config, math, random


class Vehiculo:

    def __init__(self, posicion, rotacion, carril):
        self.posicion = posicion
        self.rotacion = rotacion
        self.carril = carril

        self.velocidad = 0.0
        self.velocidad_objetivo = random.uniform(
            config.VELOCIDAD_MINIMA,
            config.VELOCIDAD_MAXIMA
        )
        self.velocidad_crucero = self.velocidad_objetivo
        
        self.ancho, self.alto, self.largo = 0.8, 0.6, 1.8
        self.color = random.choice(config.COLORES_VEHICULOS)

        self.activo = True
        self.en_accidente = False
        self.tiempo_accidente = 0

        # SISTEMA DE MEMORIA DE SEMÁFORO 
        self.infractor = random.random() < 0.03  # 3% infractores
        self.ya_cruzo_interseccion = False  
        self.estado_semaforo = "LIBRE"  
        
        self.actualizar_bbox()

    # BBOX
    def actualizar_bbox(self):
        m = 0.1
        self.bbox = ColisionAABB(
            Vector3(
                self.posicion.x - self.ancho/2 - m,
                self.posicion.y,
                self.posicion.z - self.largo/2 - m
            ),
            Vector3(
                self.posicion.x + self.ancho/2 + m,
                self.posicion.y + self.alto,
                self.posicion.z + self.largo/2 + m
            )
        )

    # CÁLCULO DE DISTANCIA PROYECTADA
    def _distancia_a_punto(self, punto):
        """
        Calcula distancia PROYECTADA desde el vehículo hasta un punto.
        Retorna POSITIVO si el punto está adelante, NEGATIVO si está atrás.
        """
        rad = math.radians(self.rotacion)
        dir_x = math.sin(rad)
        dir_z = math.cos(rad)

        dx = punto.x - self.posicion.x
        dz = punto.z - self.posicion.z

        # Producto punto: proyección en dirección del movimiento
        return dx * dir_x + dz * dir_z

    # ACTUALIZAR - LÓGICA PRINCIPAL
    def actualizar(self, semaforo_cercano=None, vehiculo_delante=None):

        if not self.activo or self.en_accidente:
            if self.en_accidente:
                self.tiempo_accidente += 1
                if self.tiempo_accidente > 300:
                    self.activo = False
            return

        # PASO 1: EVALUAR SEMÁFORO 
        self._evaluar_semaforo(semaforo_cercano)

        # PASO 2: SEGUIR VEHÍCULO DELANTE 
        self._seguir_vehiculo_delante(vehiculo_delante)

        # PASO 3: APLICAR FÍSICA (aceleración/frenado) 
        self._aplicar_fisica()

        # PASO 4: MOVER VEHÍCULO 
        self._mover()

    # EVALUAR SEMÁFORO
    def _evaluar_semaforo(self, semaforo):
        """
        Lógica PROFESIONAL de semáforo:
        1. Ignora semáforo si ya cruzó
        2. Detecta distancia a CRUCE PEATONAL y SEMÁFORO
        3. Decide: LIBRE | APROXIMANDO | FRENANDO | DETENIDO | CRUZANDO
        """
        
        # Si ya cruzó o es infractor, ignorar semáforo
        if self.ya_cruzo_interseccion or self.infractor or not semaforo:
            self.velocidad_objetivo = self.velocidad_crucero
            return

        # Calcular distancias a puntos críticos
        dist_stop = self._distancia_a_punto(self.carril.pos_stop_line)

        
        # Usar SOLO la línea de stop para la parada (evita paradas en semáforos de otras avenidas)
        dist_objetivo = dist_stop

        #VERIFICAR SI YA PASÓ EL CRUCE PEATONAL
        dist_crosswalk = self._distancia_a_punto(self.carril.pos_crosswalk)
        if dist_crosswalk < -1.0:
            self.ya_cruzo_interseccion = True
            self.estado_semaforo = "CRUZANDO"
            self.velocidad_objetivo = self.velocidad_crucero
            return

        # OBTENER ESTADO DEL SEMÁFORO
        puede_pasar = semaforo.puede_pasar()  # Verde
        es_amarillo = semaforo.debe_prepararse()  # Amarillo

        # LÓGICA DE DECISIÓN POR DISTANCIA Y COLOR
        
        if dist_objetivo <= 2.0: 
            if puede_pasar:
                # Verde y cerca → CRUZAR
                self.estado_semaforo = "CRUZANDO"
                self.velocidad_objetivo = self.velocidad_crucero
            else:
                # Rojo/Amarillo y MUY cerca → DETENCIÓN TOTAL
                self.estado_semaforo = "DETENIDO"
                self.velocidad = 0
                self.velocidad_objetivo = 0
        
        elif 2.0 < dist_objetivo <= 6.0:
            if puede_pasar:
                # Verde → seguir normal
                self.estado_semaforo = "APROXIMANDO"
                self.velocidad_objetivo = self.velocidad_crucero
            else:
                # Rojo → FRENADO DE EMERGENCIA
                self.estado_semaforo = "FRENANDO"
                # Reducción agresiva de velocidad
                factor = (dist_objetivo - 2.0) / 4.0 
                self.velocidad_objetivo = self.velocidad_crucero * factor * 0.2
        
        elif 6.0 < dist_objetivo <= 10.0:
            if puede_pasar:
                # Verde → continuar
                self.estado_semaforo = "LIBRE"
                self.velocidad_objetivo = self.velocidad_crucero
                
            elif es_amarillo:
                # Amarillo → DECISIÓN HUMANA
                if dist_objetivo < 8.0:
                    # Muy cerca → mejor cruzar
                    self.estado_semaforo = "CRUZANDO"
                    self.velocidad_objetivo = self.velocidad_crucero
                else:
                    # Lejos → frenar
                    self.estado_semaforo = "FRENANDO"
                    factor = (dist_objetivo - 6.0) / 4.0
                    self.velocidad_objetivo = self.velocidad_crucero * factor * 0.5
                    
            else:
                # Rojo → FRENADO PROGRESIVO
                self.estado_semaforo = "FRENANDO"
                factor = (dist_objetivo - 6.0) / 4.0  # 0-1
                factor = max(0.3, min(1.0, factor))
                self.velocidad_objetivo = self.velocidad_crucero * factor
        
        else:
            # Aún lejos, velocidad normal
            self.estado_semaforo = "LIBRE"
            self.velocidad_objetivo = self.velocidad_crucero

    # SEGUIR VEHÍCULO DELANTE
    def _seguir_vehiculo_delante(self, vehiculo_delante):
        """Mantiene distancia de seguridad con el vehículo de adelante"""
        
        if not vehiculo_delante or self.en_accidente:
            return

        dist = self.posicion.distancia(vehiculo_delante.posicion)

        # Zona CRÍTICA: muy cerca
        if dist < config.DISTANCIA_SEGURIDAD * 0.7:
            self.velocidad_objetivo = 0  # Frenar completamente
            
        # Zona de AJUSTE: cerca
        elif dist < config.DISTANCIA_SEGURIDAD * 1.5:
            # Igualar velocidad del de adelante
            factor = (dist / (config.DISTANCIA_SEGURIDAD * 1.5)) ** 2
            self.velocidad_objetivo = min(
                self.velocidad_objetivo,
                vehiculo_delante.velocidad * factor
            )
            
        # Zona NORMAL: distancia segura
        elif dist < config.DISTANCIA_SEGURIDAD * 3.0:
            # Ajuste suave
            factor = dist / (config.DISTANCIA_SEGURIDAD * 3.0)
            self.velocidad_objetivo = min(
                self.velocidad_objetivo,
                self.velocidad_crucero * factor
            )

    # APLICAR FÍSICA
    def _aplicar_fisica(self):
        """Aplica aceleración o frenado según velocidad objetivo"""
        
        diferencia = abs(self.velocidad - self.velocidad_objetivo)
        
        if self.velocidad < self.velocidad_objetivo:
            # ACELERAR
            if self.velocidad < 0.02:
                # Arranque desde parado
                self.velocidad += config.ACELERACION_ARRANQUE
            else:
                # Aceleración normal
                self.velocidad += config.ACELERACION_NORMAL
                
        elif self.velocidad > self.velocidad_objetivo:
            # FRENAR
            if self.estado_semaforo == "DETENIDO":
                # Frenado MÁXIMO (detención total)
                self.velocidad = max(0, self.velocidad - config.ACELERACION_NORMAL * 5.0)
                
            elif diferencia > 0.15:
                # Frenado AGRESIVO
                self.velocidad -= config.ACELERACION_NORMAL * 3.0
                
            elif diferencia > 0.05:
                # Frenado NORMAL
                self.velocidad -= config.ACELERACION_NORMAL * 2.0
            else:
                # Ajuste FINO
                self.velocidad -= config.ACELERACION_NORMAL

        # Nunca velocidad negativa
        self.velocidad = max(0, self.velocidad)

    def _mover(self):
        """Aplica el movimiento según velocidad actual"""
        
        if self.velocidad > 0.001:
            rad = math.radians(self.rotacion)
            self.posicion.x += math.sin(rad) * self.velocidad
            self.posicion.z += math.cos(rad) * self.velocidad
            self.actualizar_bbox()

    def renderizar(self):

        if not self.activo:
            return

        glPushMatrix()
        glTranslatef(self.posicion.x, self.posicion.y, self.posicion.z)
        glRotatef(-self.rotacion, 0, 1, 0)

        # Color especial si está en accidente
        if self.en_accidente:
            glColor3f(
                1.0 if (self.tiempo_accidente // 10) % 2 == 0 else 0.5,
                0.0,
                0.0
            )
        else:
            glColor3f(*self.color)

        # Carrocería
        glPushMatrix()
        glTranslatef(0, self.alto/2, 0)
        dibujar_cubo(self.ancho, self.alto, self.largo)
        glPopMatrix()

        # Cabina/ventanas
        glPushMatrix()
        glTranslatef(0, self.alto + 0.15, -0.2)
        glColor3f(0.2, 0.2, 0.3)
        dibujar_cubo(self.ancho * 0.8, 0.3, self.largo * 0.5)
        glPopMatrix()

        # Ruedas
        glColor3f(0.1, 0.1, 0.1)
        for x, y, z in [
            (-self.ancho/2-0.05, 0.2, self.largo/3),
            (self.ancho/2+0.05, 0.2, self.largo/3),
            (-self.ancho/2-0.05, 0.2, -self.largo/3),
            (self.ancho/2+0.05, 0.2, -self.largo/3)
        ]:
            glPushMatrix()
            glTranslatef(x, y, z)
            glRotatef(90, 0, 0, 1)
            dibujar_cilindro(0.2, 0.1, 8)
            glPopMatrix()

        glPopMatrix()

    def marcar_accidente(self):
        self.en_accidente = True
        self.velocidad = self.velocidad_objetivo = 0.0

    def esta_fuera_de_limites(self, limite=60):
        return (
            abs(self.posicion.x) > limite
            or abs(self.posicion.z) > limite
        )