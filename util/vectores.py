"""Utilidades para operaciones con vectores y matemáticas"""
import math

class Vector3:
    """Clase para manejar vectores 3D"""
    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x, self.y, self.z = x, y, z
    
    def __add__(self, other):
        return Vector3(self.x + other.x, self.y + other.y, self.z + other.z)
    
    def __sub__(self, other):
        return Vector3(self.x - other.x, self.y - other.y, self.z - other.z)
    
    def __mul__(self, scalar):
        return Vector3(self.x * scalar, self.y * scalar, self.z * scalar)
    
    def __truediv__(self, scalar):
        return Vector3(self.x / scalar, self.y / scalar, self.z / scalar)
    
    def magnitud(self):
        return math.sqrt(self.x**2 + self.y**2 + self.z**2)
    
    def normalizar(self):
        mag = self.magnitud()
        return self / mag if mag > 0 else Vector3()
    
    def distancia(self, other):
        return (self - other).magnitud()
    
    def tuple(self):
        return (self.x, self.y, self.z)

def interpolar(a, b, t):
    return a + (b - a) * t

def clamp(valor, minimo, maximo):
    return max(minimo, min(valor, maximo))
