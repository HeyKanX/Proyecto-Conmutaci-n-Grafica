"""Sistema de gestión de tráfico"""
import random, math
from simulacion.vehiculo import Vehiculo
from util.vectores import Vector3
from util.colisiones import detectar_colision_vehiculos
import config

class GestorTrafico:
    def __init__(self, metricas):
        self.carriles = []
        self.todos_vehiculos = []
        self.metricas = metricas
        self.contador_spawn = 0
        self.intervalo_spawn = int(30 / max(config.DENSIDAD_TRAFICO, 0.1))
        
    def agregar_carril(self, carril):
        self.carriles.append(carril)
    
    def generar_vehiculo(self, carril):
        """Genera un nuevo vehículo en el carril si hay espacio"""
        for v in carril.vehiculos:
            if v.posicion.distancia(carril.posicion_inicial) < 5.0:
                return None
                
        vehiculo = Vehiculo(
            Vector3(carril.posicion_inicial.x, carril.posicion_inicial.y, carril.posicion_inicial.z),
            carril.direccion, 
            carril
        )
        carril.agregar_vehiculo(vehiculo)
        self.todos_vehiculos.append(vehiculo)
        return vehiculo
    
    def actualizar(self, semaforos):
        """Actualiza todos los vehículos y sus interacciones"""
        
        self.contador_spawn += 1
        if self.contador_spawn >= self.intervalo_spawn:
            self.contador_spawn = 0
            if self.carriles:
                carril_elegido = random.choice(self.carriles)  
                self.generar_vehiculo(carril_elegido)
        
        # Actualizar cada vehículo
        for vehiculo in self.todos_vehiculos:
            if not vehiculo.activo:
                continue
            
            # Encontrar semáforo relevante (usando ID asignado al carril)
            semaforo_cercano = self._encontrar_semaforo_correcto(vehiculo, semaforos)
            
            # Encontrar vehículo adelante
            vehiculo_delante = vehiculo.carril.obtener_vehiculo_delante(vehiculo)
            
            # Actualizar vehículo
            vehiculo.actualizar(semaforo_cercano, vehiculo_delante)
            
            # Verificar si salió del límite
            if vehiculo.esta_fuera_de_limites(config.LIMITE_CARRIL):
                vehiculo.activo = False
                self.metricas.registrar_vehiculo_paso()
            
            # Actualizar métricas
            self.metricas.actualizar_velocidad(vehiculo.velocidad)
        
        # Detectar colisiones
        self._detectar_colisiones()
        
        # Limpiar vehículos inactivos
        self._limpiar_vehiculos()
    
    def _encontrar_semaforo_correcto(self, vehiculo, semaforos):
        """
        Encuentra el semáforo ASIGNADO al carril del vehículo.
        Usa el semaforo_id del carril para una asignación precisa.
        """
        
        # Obtener el ID del semáforo asignado al carril
        semaforo_id = vehiculo.carril.semaforo_id
        
        # Buscar el semáforo con ese ID
        for sem in semaforos:
            if sem.id == semaforo_id:
                return sem
        
        # Si no se encuentra, devolver None
        return None
    
    def _detectar_colisiones(self):
        """Detecta colisiones entre vehículos en la intersección"""
        
        activos = [v for v in self.todos_vehiculos if v.activo and not v.en_accidente]

        for i, v1 in enumerate(activos):
            for v2 in activos[i+1:]:

                # Verificar colisión
                if not detectar_colision_vehiculos(v1, v2):
                    continue

                # Solo registrar si son direcciones perpendiculares
                diff_rot = abs(v1.rotacion - v2.rotacion) % 180
                if diff_rot < 45:  
                    continue

                # Solo dentro de la zona de intersección
                if abs(v1.posicion.x) > 10 or abs(v1.posicion.z) > 10:
                    continue

                # Marcar accidente
                v1.marcar_accidente()
                v2.marcar_accidente()
                self.metricas.registrar_accidente(v1.posicion)
                print(f"Accidente detectado entre {v1} y {v2} en {v1.posicion}") 
    
    def _limpiar_vehiculos(self):
        """Elimina vehículos inactivos de las listas"""
        self.todos_vehiculos = [v for v in self.todos_vehiculos if v.activo]
        for carril in self.carriles:
            carril.limpiar_vehiculos_inactivos()
    
    def renderizar_todos(self):
        """Renderiza todos los vehículos activos"""
        for vehiculo in self.todos_vehiculos:
            vehiculo.renderizar()
    
    def obtener_estadisticas(self):
        """Retorna estadísticas del tráfico actual"""
        activos = len([v for v in self.todos_vehiculos if v.activo])
        en_accidente = len([v for v in self.todos_vehiculos if v.en_accidente])
        return {
            'vehiculos_activos': activos, 
            'vehiculos_en_accidente': en_accidente, 
            'total_vehiculos': len(self.todos_vehiculos)
        }