from calculos import *
import sys
import numpy as np
from PyQt6.QtOpenGLWidgets import QOpenGLWidget
from OpenGL.GL import *
from OpenGL.GLU import *
from stl import mesh



class render(QOpenGLWidget):
    def __init__(self, stl, tupla=(0.0, 0.0, 0.0), parent=None):
        super().__init__(parent)
        self.ruta_stl = stl
        self.vertices = None
        self.normales = None
        self.actitud = tupla

        self.offset_pitch = 0.0
        self.offset_roll = 0.0
        self.offset_yaw = 0.0
        
        self.cargar_stl()
        self.q_actual = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)



    def actualizar_actitud(self, tupla):
        self.actitud = tupla

    def cargar_stl(self):
        try:
            malla = mesh.Mesh.from_file(self.ruta_stl)
            centro = np.mean(malla.vectors.reshape(-1, 3), axis=0)
            self.vertices = malla.vectors - centro
            self.normales = malla.normals
            print(f"Modelo 3D cargado. Triángulos: {len(self.vertices)}")
        except Exception as e:
            print(f" {e}")
            sys.exit(1)

    def actualizar_fotograma(self):
        p_raw, r_raw, y_raw = self.actitud

        p = p_raw - self.offset_pitch
        r = r_raw - self.offset_roll
        y = (y_raw - self.offset_yaw) % 360.0

        q_objetivo = euler_a_cuaternion(p, r, y)
        self.q_actual = slerp(self.q_actual, q_objetivo, 0.20)
        self.update()

    def initializeGL(self):
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

        # Fondo #242424 para integrarse con el tema de las gráficas
        glClearColor(0.14, 0.14, 0.14, 1.0)

        glLightfv(GL_LIGHT0, GL_POSITION, [1.0, 2.0, 3.0, 0.0])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.35, 0.35, 0.35, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.45, 0.45, 0.45, 1.0])
        glLightfv(GL_LIGHT0, GL_SPECULAR, [0.0, 0.0, 0.0, 1.0])
        glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, [0.0, 0.0, 0.0, 1.0])

        self.lista_modelo = glGenLists(1)
        glNewList(self.lista_modelo, GL_COMPILE)
        if self.vertices is not None:
            glBegin(GL_TRIANGLES)
            for i in range(len(self.vertices)):
                glNormal3fv(self.normales[i])
                glVertex3fv(self.vertices[i][0])
                glVertex3fv(self.vertices[i][1])
                glVertex3fv(self.vertices[i][2])
            glEnd()
        glEndList()

    def resizeGL(self, w, h):
        glViewport(0, 0, w, h)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45.0, w / max(1, h), 0.1, 1000.0)
        glMatrixMode(GL_MODELVIEW)

    def paintGL(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()

        glTranslatef(0.0, 0.0, -110.0)
        glRotatef(20.0, 1.0, 0.0, 0.0)

        matriz = cuaternion_a_matriz_opengl(self.q_actual)
        glMultMatrixf(matriz)

        #Por si el STL del cohete aparece acostado
        glRotatef(-90.0, 1.0, 0.0, 0.0)

        if hasattr(self, 'lista_modelo'):
            glColor3f(0.23, 0.54, 1.0)
            glCallList(self.lista_modelo)