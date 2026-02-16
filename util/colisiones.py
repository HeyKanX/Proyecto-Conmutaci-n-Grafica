"""Sistema de detección y manejo de colisiones"""
import math
from util.vectores import Vector3

class ColisionAABB:
    def __init__(self, min_punto, max_punto):
        self.min = min_punto
        self.max = max_punto
    
    def intersecta(self, otro):
        return (self.min.x <= otro.max.x and self.max.x >= otro.min.x and
                self.min.y <= otro.max.y and self.max.y >= otro.min.y and
                self.min.z <= otro.max.z and self.max.z >= otro.min.z)

def detectar_colision_vehiculos(v1, v2):
    return v1.bbox.intersecta(v2.bbox)

def distancia_2d(pos1, pos2):
    dx = pos1.x - pos2.x
    dz = pos1.z - pos2.z
    return math.sqrt(dx*dx + dz*dz)
