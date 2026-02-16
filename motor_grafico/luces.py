"""Sistema de iluminación"""
from OpenGL.GL import *

class SistemaLuces:
    def __init__(self):
        self.habilitado = True
        self.luces_puntuales = [] 
        
    def configurar(self):
        if not self.habilitado:
            return
        glEnable(GL_LIGHTING)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
        
        # Luz ambiente reducida para mejor contraste
        glLightModelfv(GL_LIGHT_MODEL_AMBIENT, [0.15, 0.15, 0.15, 1.0])  
        
        # Luz direccional principal
        glEnable(GL_LIGHT0)
        glLightfv(GL_LIGHT0, GL_POSITION, [1.0, 1.5, 1.0, 0.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.7, 0.7, 0.7, 1.0])
        glMaterialfv(GL_FRONT, GL_SPECULAR, [0.6, 0.6, 0.6, 1.0])
        glMaterialf(GL_FRONT, GL_SHININESS, 32.0)
        
        # Habilitar sombras básicas con stencil (simple)
        glEnable(GL_STENCIL_TEST)
        glStencilFunc(GL_ALWAYS, 1, 0xFF)
        glStencilOp(GL_KEEP, GL_KEEP, GL_REPLACE)
        
    def configurar_luces_postes(self, decoracion):
        """Configura luces puntuales para postes de luz (máximo 7 para evitar errores de OpenGL)"""
        if not self.habilitado:
            return
        
        for luz_id in self.luces_puntuales:
            glDisable(luz_id)
        
        self.luces_puntuales = []
        max_luces = 7  
        for i, poste in enumerate(decoracion.postes):
            if i >= max_luces:
                break  
            
            luz_id = GL_LIGHT1 + i 
            glEnable(luz_id)
            # Posición de la luz
            pos_x = poste.x
            pos_y = poste.altura + 0.7  
            pos_z = poste.z
            
            glLightfv(luz_id, GL_POSITION, [pos_x, pos_y, pos_z, 1.0])  
            glLightfv(luz_id, GL_DIFFUSE, [0.9, 0.9, 0.7, 1.0])  
            glLightf(luz_id, GL_CONSTANT_ATTENUATION, 1.0)
            glLightf(luz_id, GL_LINEAR_ATTENUATION, 0.05)  
            glLightf(luz_id, GL_QUADRATIC_ATTENUATION, 0.005)
            
            self.luces_puntuales.append(luz_id)
        
    def actualizar(self):
        pass
        
    def alternar(self):
        self.habilitado = not self.habilitado
        if self.habilitado:
            glEnable(GL_LIGHTING)
            glEnable(GL_STENCIL_TEST)
        else:
            glDisable(GL_LIGHTING)
            glDisable(GL_STENCIL_TEST)
            for luz_id in self.luces_puntuales:
                glDisable(luz_id)