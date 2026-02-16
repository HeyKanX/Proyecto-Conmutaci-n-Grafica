"""Sistema de métricas de tráfico"""
import time

class MetricasTrafico:
    def __init__(self):
        self.vehiculos_pasados = 0
        self.accidentes = []
        self.velocidades = []
        self.tiempo_inicio = time.time()
        self.tiempo_total = 0
        self.colisiones_evitadas = 0 
        
    def registrar_vehiculo_paso(self):
        """Registra que un vehículo pasó por la intersección"""
        self.vehiculos_pasados += 1
        
    def registrar_accidente(self, posicion):
        """Registra un accidente en la posición dada"""
        self.accidentes.append({
            'posicion': posicion,
            'tiempo': self.tiempo_total
        })
        print(f"Accidente registrado en {posicion} - Total accidentes: {len(self.accidentes)}")  # Debug para confirmar registro
        
    def actualizar_velocidad(self, velocidad):
        """Actualiza las métricas de velocidad"""
        self.velocidades.append(velocidad)
        if len(self.velocidades) > 1000:  
            self.velocidades = self.velocidades[-1000:]
            
    def actualizar_tiempo(self, delta_tiempo):
        """Actualiza el tiempo total de simulación"""
        self.tiempo_total += delta_tiempo / 1000.0 
        
    def obtener_estadisticas(self):
        """Retorna estadísticas generales"""
        velocidad_promedio = sum(self.velocidades) / len(self.velocidades) if self.velocidades else 0
        return {
            'vehiculos_pasados': self.vehiculos_pasados,
            'total_accidentes': len(self.accidentes),
            'velocidad_promedio': velocidad_promedio,
            'tiempo_simulacion': self.tiempo_total
        }
    
    def obtener_accidentes_detallados(self):
        """Retorna detalles de todos los accidentes"""
        return self.accidentes
    
    # Métodos agregados para compatibilidad con render.py
    def obtener_tiempo_transcurrido(self):
        """Retorna el tiempo total transcurrido"""
        return self.tiempo_total
    
    def obtener_tasa_accidentes(self):
        """Retorna la tasa de accidentes por minuto"""
        if self.tiempo_total > 0:
            return len(self.accidentes) / (self.tiempo_total / 60.0)
        return 0
    
    @property
    def accidentes_totales(self):
        """Propiedad para total de accidentes"""
        return len(self.accidentes)