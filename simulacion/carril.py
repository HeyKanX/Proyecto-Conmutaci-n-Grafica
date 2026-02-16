"""Clase Carril - CON CRUCES PEATONALES DEFINIDOS"""
from util.vectores import Vector3
import config, math
from util.colisiones import distancia_2d

class Carril:

    DIRECCION_NORTE = 0
    DIRECCION_SUR = 180
    DIRECCION_ESTE = 90
    DIRECCION_OESTE = 270

    def __init__(self, posicion_inicial, direccion, ancho=None, semaforo_id=None):

        self.posicion_inicial = posicion_inicial
        self.direccion = direccion
        self.ancho = ancho or config.ANCHO_CARRIL
        self.vehiculos = []
        self.semaforo_id = semaforo_id 

        self._calcular_posiciones_criticas()

    def _calcular_posiciones_criticas(self):
        """
        Calcula las posiciones de:
        1. Cruce peatonal (CROSSWALK) - Antes de la intersección
        2. Línea de stop (STOP LINE) - Justo antes del semáforo
        """
        
        # Distancias desde el centro de la intersección
        mitad_interseccion = config.ZONA_INTERSECCION / 2
        
        dist_crosswalk = mitad_interseccion + 2.0 
        
        dist_stop = 7.0
        
        if self.direccion == self.DIRECCION_NORTE:
            self.pos_crosswalk = Vector3(self.posicion_inicial.x, 0, -dist_crosswalk) 
            self.pos_stop_line = Vector3(self.posicion_inicial.x, 0, -dist_stop)  

        elif self.direccion == self.DIRECCION_SUR:
            self.pos_crosswalk = Vector3(self.posicion_inicial.x, 0, dist_crosswalk) 
            self.pos_stop_line = Vector3(self.posicion_inicial.x, 0, dist_stop)  

        elif self.direccion == self.DIRECCION_ESTE:
            self.pos_crosswalk = Vector3(-dist_crosswalk, 0, self.posicion_inicial.z)  
            self.pos_stop_line = Vector3(-dist_stop, 0, self.posicion_inicial.z)  

        elif self.direccion == self.DIRECCION_OESTE:
            self.pos_crosswalk = Vector3(dist_crosswalk, 0, self.posicion_inicial.z)  
            self.pos_stop_line = Vector3(dist_stop, 0, self.posicion_inicial.z) 

    def agregar_vehiculo(self, v):
        """Agrega un vehículo a este carril"""
        self.vehiculos.append(v)

    def remover_vehiculo(self, v):
        """Remueve un vehículo de este carril"""
        if v in self.vehiculos:
            self.vehiculos.remove(v)

    def obtener_vehiculo_delante(self, vehiculo):
        """
        Encuentra el vehículo más cercano ADELANTE del vehículo dado.
        Usa proyección vectorial para determinar correctamente "adelante".
        """
        
        mas_cercano = None
        dist_min = 999999

        # Dirección del vehículo
        rad = math.radians(vehiculo.rotacion)
        dir_x = math.sin(rad)
        dir_z = math.cos(rad)

        for otro in self.vehiculos:

            if otro == vehiculo or not otro.activo:
                continue

            # Vector hacia el otro vehículo
            dx = otro.posicion.x - vehiculo.posicion.x
            dz = otro.posicion.z - vehiculo.posicion.z

            # Proyección: solo vehículos ADELANTE
            proyeccion = dx * dir_x + dz * dir_z
            
            if proyeccion <= 0:
                continue

            # Distancia real
            dist = distancia_2d(vehiculo.posicion, otro.posicion)
            
            if dist < dist_min:
                dist_min = dist
                mas_cercano = otro

        return mas_cercano

    def limpiar_vehiculos_inactivos(self):
        """Elimina vehículos inactivos del carril"""
        self.vehiculos = [v for v in self.vehiculos if v.activo]