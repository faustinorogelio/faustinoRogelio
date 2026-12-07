import csv
from datetime import datetime
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QGridLayout,QSizePolicy
from PyQt6.QtCore import QTimer
import pyqtgraph as pg  
import numpy as np

pg.setConfigOptions(useOpenGL=False, antialias=False)

from arduino import multihilo
from modelo import render
import time
from PyQt6.QtCore import QTimer, Qt
import os

def obtener_ruta_recurso(nombre_archivo):
    if getattr(sys, 'frozen', False):
        # Si corre como .exe compilado
        base = os.path.dirname(sys.executable)
    else:
        # Si corre como script .py normal
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, nombre_archivo)

class VentanaPrincipal(QMainWindow):
    def __init__(self):


        


        super().__init__()


        self.visor_3d = render(obtener_ruta_recurso("rocket.stl"), (0.0, 0.0, 0.0))
        self.visor_3d.setWindowFlags(Qt.WindowType.SubWindow)
        self.visor_3d.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
      


        self.operador = multihilo()


        #CREACION DEL CSV
        fecha_hoy = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.nombre_archivo = f"Vuelo_{fecha_hoy}.csv"
        
        self.archivo_csv = open(self.nombre_archivo, mode='w', newline='')
        self.escritor_csv = csv.writer(self.archivo_csv)
        self.escritor_csv.writerow(["Tiempo", "Altitud", "Velocidad", "AccX", "AccY", "AccZ", "Latitud", "Longitud", "Pitch", "Roll", "Yaw"])

        self.setWindowTitle("ESTACION TERRENA")
        self.setMinimumSize(200,150)

        #VALORES SOBRE LOS QUE EMPIEZAN LAS GRAFICAS.
        self.graf_alt, self.curva_alt, self.datos_alt = self.crear_grafica("Altitud", "Metros", 500.0, 0, 1100)
        

        self.graf_vel, self.curva_vel, self.datos_vel = self.crear_grafica("Velocidad", "m/s", 0.0, -60, 60)
        

        self.graf_ax, self.curva_ax, self.datos_ax = self.crear_grafica("Aceleración X", "m/s²", 0.0, -5, 5)
        self.graf_ay, self.curva_ay, self.datos_ay = self.crear_grafica("Aceleración Y", "m/s²", 0.0, -5, 5)
        

        self.graf_az, self.curva_az, self.datos_az = self.crear_grafica("Aceleración Z", "m/s²", 9.81, 0, 20)
        

        self.graf_lat, self.curva_lat, self.datos_lat = self.crear_grafica("Latitud", "°", 19.7027, 19.7020, 19.7035)
        self.graf_lon, self.curva_lon, self.datos_lon = self.crear_grafica("Longitud", "°", -101.1923, -101.1930, -101.1915)

        #CREACION OBJETOS GRAFICAS
        cuadricula_graficas = QGridLayout()
        cuadricula_graficas.addWidget(self.graf_alt, 0, 0)
        cuadricula_graficas.addWidget(self.graf_vel, 0, 1)
        cuadricula_graficas.addWidget(self.graf_ax, 1, 0)
        cuadricula_graficas.addWidget(self.graf_ay, 1, 1)
        cuadricula_graficas.addWidget(self.graf_az, 2, 0)
        cuadricula_graficas.addWidget(self.graf_lat, 2, 1)
        cuadricula_graficas.addWidget(self.graf_lon, 3, 0) 
        cuadricula_graficas.addWidget(self.visor_3d,3,1)


        self.visor_3d.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        
                # Forzar que las 4 filas y 2 columnas tengan exactamente el mismo peso sin negociar tamaños
        for fila in range(4):
            cuadricula_graficas.setRowStretch(fila, 1)
        for col in range(2):
            cuadricula_graficas.setColumnStretch(col, 1)

        self.botonENCENDERLED1 = QPushButton("Encender LED 1")
        self.botonENCENDERLED2 = QPushButton("Encender LED 2")
        self.botonENCENDERLED3 = QPushButton("Encender LED 3")
        self.boton_cerrar = QPushButton("Cerrar Aplicación")
        
        estilo = """
            QPushButton {
                background-color: %s; 
                border-radius: 8px; 
                padding: 12px; 
                font-weight: bold;
                border: 1px solid #ccc;
                color: black;
            }
            QPushButton:hover { background-color: #f0f0f0; }
        """

        #BOTONES
        self.botonENCENDERLED1.setStyleSheet(estilo % "#3b89ff") 
        self.botonENCENDERLED2.setStyleSheet(estilo % "#3b89ff") 
        self.botonENCENDERLED3.setStyleSheet(estilo % "#3b89ff") 
        self.boton_cerrar.setStyleSheet(estilo % "#97837b")      
        
        self.botonENCENDERLED1.setFixedSize(300, 80)
        self.botonENCENDERLED2.setFixedSize(300, 80)
        self.botonENCENDERLED3.setFixedSize(300, 80)
        self.boton_cerrar.setFixedSize(300, 80)

        self.botonENCENDERLED1.clicked.connect(lambda: self.operador.send_command(2,1))
        self.botonENCENDERLED2.clicked.connect(lambda: self.operador.send_command(3, 1))
        self.botonENCENDERLED3.clicked.connect(lambda: self.operador.send_command(4, 1))
        self.boton_cerrar.clicked.connect(self.close)

        columna_botones = QVBoxLayout()
        columna_botones.addWidget(self.botonENCENDERLED1)
        columna_botones.addSpacing(15) 
        columna_botones.addWidget(self.botonENCENDERLED2)
        columna_botones.addSpacing(15)
        columna_botones.addWidget(self.botonENCENDERLED3)
        columna_botones.addSpacing(30)
        columna_botones.addWidget(self.boton_cerrar)
        columna_botones.addStretch()

        disposicion_horizontal = QHBoxLayout()
       
        disposicion_horizontal.addLayout(cuadricula_graficas, stretch=4) 
        disposicion_horizontal.addLayout(columna_botones, stretch=1)

        contenedor = QWidget()
        contenedor.setLayout(disposicion_horizontal)
        self.setCentralWidget(contenedor)

        self.ultimo_tiempo = time.time()
        self.contador_csv = 0

        self.operador.data_signal.connect(self.recibir_datos)
        self.operador.start()

        self.timer_render = QTimer()
        self.timer_render.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer_render.timeout.connect(self.actualizar_pantalla)
        self.timer_render.start(50)


    #GRAFICA CONSTRUCTORA
    def crear_grafica(self, titulo, unidad, valor_inicial=0.0, y_min=None, y_max=None):
        grafica = pg.PlotWidget(title=titulo)

        grafica.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        grafica.showGrid(x=True, y=True, alpha=0.3) 
        grafica.setLabel('left', titulo, units=unidad)
        grafica.setLabel('bottom', 'Lecturas')
        grafica.setBackground('#242424') 
        
        # Fijar eje X evita que ViewBox recalcule boundingRect en cada frame
        grafica.setXRange(0, 100, padding=0)
        grafica.enableAutoRange(axis='x', enable=False)
        
        if y_min is not None and y_max is not None:
            grafica.setYRange(y_min, y_max, padding=0)
            grafica.enableAutoRange(axis='y', enable=False)
            
        curva = grafica.plot(pen=pg.mkPen(color=(59, 137, 255), width=2)) 
        datos = np.full(100, valor_inicial, dtype=np.float32)
        return grafica, curva, datos

    #FUNCION DE RECEPCION
    def recibir_datos(self, valores):
        if valores is not None:

            if not hasattr(self, 'archivo_csv') or self.archivo_csv.closed:
                return


            alt, vel, ax, ay, az, lat, lon, self.pitch, self.roll, self.yaw = valores

            self.visor_3d.actualizar_actitud((float(self.pitch), float(self.roll), float(self.yaw)))

            self.datos_alt = np.roll(self.datos_alt, -1)
            self.datos_alt[-1] = float(alt)

            self.datos_vel = np.roll(self.datos_vel, -1)
            self.datos_vel[-1] = float(vel)

            self.datos_ax = np.roll(self.datos_ax, -1)
            self.datos_ax[-1] = float(ax)

            self.datos_ay = np.roll(self.datos_ay, -1)
            self.datos_ay[-1] = float(ay)

            self.datos_az = np.roll(self.datos_az, -1)
            self.datos_az[-1] = float(az)

            self.datos_lat = np.roll(self.datos_lat, -1)
            self.datos_lat[-1] = float(lat)

            self.datos_lon = np.roll(self.datos_lon, -1)
            self.datos_lon[-1] = float(lon)

            tiempo_exacto = datetime.now().strftime("%H:%M:%S.%f")[:-3]
            self.escritor_csv.writerow([tiempo_exacto] + list(valores))
            
            self.contador_csv += 1
            if self.contador_csv >= 20:
                ahora = time.time()
                hz = 20.0 / (ahora - self.ultimo_tiempo)
                print(f"Velocidad: {hz:.1f} Hz")
                self.ultimo_tiempo = ahora
                self.archivo_csv.flush()
                self.contador_csv = 0
            

    def actualizar_pantalla(self):
        # Esta función es la única autorizada para "dibujar" en la pantalla
        self.curva_alt.setData(self.datos_alt)
        self.curva_vel.setData(self.datos_vel)
        self.curva_ax.setData(self.datos_ax)
        self.curva_ay.setData(self.datos_ay)
        self.curva_az.setData(self.datos_az)
        self.curva_lat.setData(self.datos_lat)
        self.curva_lon.setData(self.datos_lon)

        self.visor_3d.actualizar_fotograma()


    def closeEvent(self, evento):
        self.timer_render.stop()
        try:
            self.operador.data_signal.disconnect(self.recibir_datos)
        except Exception:
            pass
        self.operador.detener()
        if hasattr(self, 'archivo_csv') and not self.archivo_csv.closed:
            self.archivo_csv.flush()
            self.archivo_csv.close()
        evento.accept()

if __name__ == "__main__":
    from PyQt6.QtGui import QSurfaceFormat
    from PyQt6.QtCore import Qt

    formato = QSurfaceFormat()
    formato.setVersion(2, 1)
    formato.setProfile(QSurfaceFormat.OpenGLContextProfile.CompatibilityProfile)
    formato.setDepthBufferSize(24)
    QSurfaceFormat.setDefaultFormat(formato)
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)

    app = QApplication(sys.argv)
    ventana = VentanaPrincipal()
    ventana.showMaximized()
    sys.exit(app.exec())