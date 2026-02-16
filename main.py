"""Simulador de Tráfico 3D - Intersección Av. Los Héroes con Av. San Juan"""
import sys
import pygame
import random
from OpenGL.GL import *
from OpenGL.GLU import *

from motor_grafico.render import Renderer
from motor_grafico.camara import Camara
from motor_grafico.luces import SistemaLuces

from simulacion.vehiculo import Vehiculo
from simulacion.semaforo import Semaforo, ControladorSemaforos
from simulacion.trafico import GestorTrafico
from simulacion.carril import Carril

from entorno.interseccion import Interseccion
from entorno.edificios import ConjuntoEdificios
from entorno.vegetacion import DecoracionUrbana

from util.metricas import MetricasTrafico
from util.vectores import Vector3
from texturas import GestorTexturas

import config

class SimuladorTrafico:
    def __init__(self, renderer):
        self.renderer = renderer
        self.camara = Camara()
        self.luces = SistemaLuces()
        
        # Inicializar métricas
        self.metricas = MetricasTrafico()
        
        # INICIALIZAR GESTOR DE TEXTURAS PRIMERO
        self.gestor_texturas = GestorTexturas()
        self.gestor_texturas.cargar_textura('edificios.jpg')
        self.gestor_texturas.cargar_textura('asfalto.jpg')
        
        # Inicializar entorno CON gestor de texturas
        self.interseccion = Interseccion(gestor_texturas=self.gestor_texturas)
        self.edificios = ConjuntoEdificios(gestor_texturas=self.gestor_texturas)
        self.decoracion = DecoracionUrbana(config.LONGITUD_AVENIDA, config.ANCHO_VEREDA)
        
        # Inicializar semáforos con IDs correctos y posiciones en esquinas de veredas
        self.semaforos = []
        self.controlador_semaforos = ControladorSemaforos()
        self._inicializar_semaforos()
        
        # Inicializar gestor de tráfico
        self.gestor_trafico = GestorTrafico(self.metricas)
        self._inicializar_carriles()
        
        # Variables de control
        self.tiempo_anterior = 0
        self.pausado = False
        self.mostrar_metricas = True
        
        # Variables para controles de cámara
        self.mouse_ultimo_x, self.mouse_ultimo_y = 0, 0
        self.mouse_presionado = False
        
    def _inicializar_semaforos(self):
        """Inicializa semáforos"""
        
        # Semáforo Rojo (ID 0) - Norte-Sur, esquina noroeste
        sem_rojo = Semaforo(
            posicion=Vector3(-10, 0, -10),
            orientacion=180,
            id=0
        )
        self.semaforos.append(sem_rojo)
        self.controlador_semaforos.agregar_semaforo_ns(sem_rojo)
        
        # Semáforo Verde (ID 1) - Norte-Sur, esquina sureste
        sem_verde = Semaforo(
            posicion=Vector3(10, 0, 10),
            orientacion=0,
            id=1
        )
        self.semaforos.append(sem_verde)
        self.controlador_semaforos.agregar_semaforo_ns(sem_verde)
        
        # Semáforo Azul (ID 2) - Este-Oeste, esquina suroeste
        sem_azul = Semaforo(
            posicion=Vector3(-10, 0, 10),
            orientacion=90,
            id=2
        )
        self.semaforos.append(sem_azul)
        self.controlador_semaforos.agregar_semaforo_eo(sem_azul)
        
        # Semáforo Amarillo (ID 3) - Este-Oeste, esquina noreste
        sem_amarillo = Semaforo(
            posicion=Vector3(10, 0, -10),
            orientacion=270,
            id=3
        )
        self.semaforos.append(sem_amarillo)
        self.controlador_semaforos.agregar_semaforo_eo(sem_amarillo)
        
    def _inicializar_carriles(self):
        """Inicializa carriles desde la intersección"""
        for carril in self.interseccion.obtener_carriles():
            self.gestor_trafico.agregar_carril(carril)
    
    def actualizar(self, tiempo_actual):
        """Actualiza la simulación"""
        if self.pausado:
            return
            
        delta_tiempo = tiempo_actual - self.tiempo_anterior
        self.tiempo_anterior = tiempo_actual
        
        # Actualizar semáforos
        self.controlador_semaforos.actualizar()
        
        # Actualizar tráfico
        self.gestor_trafico.actualizar(self.semaforos)
        
        # Actualizar métricas
        self.metricas.actualizar_tiempo(delta_tiempo)
    
    def renderizar(self):
        """Renderiza la escena completa"""
        self.renderer.limpiar()
        
        # Configurar vista y luces
        self.camara.configurar(config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        self.luces.configurar()
        self.luces.configurar_luces_postes(self.decoracion)
        self.camara.actualizar()
        
        # Renderizar entorno
        self.interseccion.renderizar()
        self.edificios.renderizar_todos()
        self.decoracion.renderizar_todos()
        
        # Renderizar semáforos
        self.controlador_semaforos.renderizar_todos()
        
        # Renderizar vehículos
        self.gestor_trafico.renderizar_todos()
        
        # Renderizar métricas si está activado
        if self.mostrar_metricas:
            self._renderizar_metricas()
        
        self.renderer.intercambiar_buffers()
    
    def _renderizar_metricas(self):
        """Renderiza métricas usando el renderer de pygame"""
        stats = self.gestor_trafico.obtener_estadisticas()
        texto = f"Vehículos activos: {stats['vehiculos_activos']} | Accidentes: {stats['vehiculos_en_accidente']}"
        self.renderer.dibujar_hud(self.metricas, self.gestor_trafico, self.renderer.obtener_fps())
    
    def manejar_eventos(self, eventos):
        """Maneja eventos de pygame"""
        teclas = pygame.key.get_pressed()
        
        # Movimiento de cámara con teclas
        teclas_dict = {
            "w": teclas[pygame.K_w],
            "s": teclas[pygame.K_s],
            "a": teclas[pygame.K_a],
            "d": teclas[pygame.K_d]
        }
        self.camara.mover_libre(teclas_dict)
        
        for evento in eventos:
            if evento.type == pygame.QUIT:
                return False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    self.pausado = not self.pausado
                elif evento.key == pygame.K_m:
                    self.mostrar_metricas = not self.mostrar_metricas
                elif evento.key == pygame.K_r:
                    self.__init__(self.renderer)
                elif evento.key == pygame.K_ESCAPE:
                    return False
                elif evento.key == pygame.K_c:
                    self.camara.siguiente_modo()
                elif evento.key == pygame.K_l:
                    self.luces.alternar()
                elif evento.key == pygame.K_i:
                    self._spawnear_infractor()
            elif evento.type == pygame.MOUSEBUTTONDOWN:
                if evento.button == 1:
                    self.mouse_presionado = True
                    self.mouse_ultimo_x, self.mouse_ultimo_y = evento.pos
                elif evento.button == 4:
                    self.camara.procesar_mouse_rueda(1)
                elif evento.button == 5:
                    self.camara.procesar_mouse_rueda(-1)
            elif evento.type == pygame.MOUSEBUTTONUP:
                if evento.button == 1:
                    self.mouse_presionado = False
            elif evento.type == pygame.MOUSEMOTION:
                if self.mouse_presionado:
                    dx = evento.pos[0] - self.mouse_ultimo_x
                    dy = evento.pos[1] - self.mouse_ultimo_y
                    self.camara.procesar_mouse_mov(dx, dy)
                    self.mouse_ultimo_x, self.mouse_ultimo_y = evento.pos
        return True
    
    def _spawnear_infractor(self):
        """Spawnea un vehículo infractor que ignora semáforos"""
        if not self.gestor_trafico.carriles:
            return
        carril_elegido = random.choice(self.gestor_trafico.carriles)
        for v in carril_elegido.vehiculos:
            if v.posicion.distancia(carril_elegido.posicion_inicial) < 5.0:
                return
        vehiculo = Vehiculo(
            Vector3(carril_elegido.posicion_inicial.x, carril_elegido.posicion_inicial.y, carril_elegido.posicion_inicial.z),
            carril_elegido.direccion,
            carril_elegido
        )
        vehiculo.infractor = True
        carril_elegido.agregar_vehiculo(vehiculo)
        self.gestor_trafico.todos_vehiculos.append(vehiculo)

# Instancia global del renderer y simulador
renderer = Renderer(config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
simulador = SimuladorTrafico(renderer)

def main():
    clock = pygame.time.Clock()
    corriendo = True
    while corriendo:
        tiempo_actual = pygame.time.get_ticks()
        
        # Manejar eventos
        eventos = pygame.event.get()
        corriendo = simulador.manejar_eventos(eventos)
        
        # Actualizar simulación
        simulador.actualizar(tiempo_actual)
        
        # Renderizar
        simulador.renderizar()
        
        # Controlar FPS
        clock.tick(config.FPS)
    
    renderer.cerrar()

if __name__ == "__main__":
    main()