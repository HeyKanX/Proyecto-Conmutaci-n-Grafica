"""Motor de renderizado principal"""
from OpenGL.GL import *
from OpenGL.GLU import *
import pygame
import config

class Renderer:
    def __init__(self, ancho, alto):
        self.ancho, self.alto = ancho, alto
        self.clock = pygame.time.Clock()
        pygame.init()
        pygame.display.set_caption(config.WINDOW_TITLE)
        self.ventana = pygame.display.set_mode((ancho, alto), pygame.DOUBLEBUF | pygame.OPENGL)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glClearColor(0.0, 0.0, 0.0, 1.0)
        glEnable(GL_CULL_FACE)
        glCullFace(GL_BACK)
        glEnable(GL_LIGHTING)
        # HABILITAR SOPORTE PARA TEXTURAS
        glEnable(GL_TEXTURE_2D)
        
    def limpiar(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    
    def intercambiar_buffers(self):
        pygame.display.flip()
        self.clock.tick(config.FPS)
    
    def obtener_fps(self):
        return self.clock.get_fps()
    
    def dibujar_texto_2d(self, texto, x, y, color=(255, 255, 255)):
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluOrtho2D(0, self.ancho, 0, self.alto)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        glDisable(GL_LIGHTING)
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_TEXTURE_2D)  # Desactivar texturas para el texto
        fuente = pygame.font.Font(None, 24)
        superficie = fuente.render(texto, True, color)
        datos = pygame.image.tostring(superficie, "RGBA", True)
        glRasterPos2d(x, self.alto - y)
        glDrawPixels(superficie.get_width(), superficie.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, datos)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
    
    def dibujar_hud(self, metricas, gestor_trafico, fps, gestor_peatones=None):
        stats = gestor_trafico.obtener_estadisticas()
        textos = [
            f"FPS: {fps:.1f}",
            f"Tiempo: {metricas.obtener_tiempo_transcurrido():.1f}s",
            f"Vehículos: {stats['vehiculos_activos']}",
            f"Accidentes: {metricas.accidentes_totales}",
            f"Tasa: {metricas.obtener_tasa_accidentes():.2f}/min",
            f"Evitadas: {metricas.colisiones_evitadas}",
        ]
        
        # Agregar estadísticas de peatones si está disponible
        if gestor_peatones:
            stats_peatones = gestor_peatones.obtener_estadisticas()
            textos.append(f"Peatones: {stats_peatones['peatones_activos']}")
        
        textos.extend(["", "Controles:", "C-Cámara L-Luces I-Infractor R-Reset ESC-Salir"])
        
        for i, texto in enumerate(textos):
            self.dibujar_texto_2d(texto, 10, 20 + i * 25, (255, 255, 255))
    
    def cerrar(self):
        pygame.quit()