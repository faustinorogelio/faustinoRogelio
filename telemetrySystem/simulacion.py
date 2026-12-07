import sys
import math
import random
import struct
import serial
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QCursor

PUERTO_EMISOR = 'COM1'
BAUDRATE = 115200

class SimuladorTelemetria(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simulador Integrado de Telemetría y Actitud")
        self.resize(450, 350)

        # Variables de actitud (controladas por mouse)
        self.pitch = 0.0
        self.roll = 0.0
        self.yaw = 0.0
        
        # Variable de tiempo para las ondas de vuelo
        self.t = 0.0

        try:
            self.ser = serial.Serial(PUERTO_EMISOR, BAUDRATE, timeout=0, write_timeout=0.1, dsrdtr=False, rtscts=False)
        except Exception as e:
            print(f"Error abriendo {PUERTO_EMISOR}: {e}")
            self.ser = None

        layout = QVBoxLayout()
        self.lbl_instrucciones = QLabel(
            "Mueve el cursor dentro de esta ventana:\n"
            "• Arriba / Abajo: Pitch (-85° a +85°)\n"
            "• Izquierda / Derecha: Roll (-90° a +90°)\n"
            "• Rueda del ratón: Yaw (0° a 360°)"
        )
        self.lbl_instrucciones.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lbl_datos = QLabel("Pitch: 0.0° | Roll: 0.0° | Yaw: 0.0°")
        self.lbl_datos.setStyleSheet("font-size: 16px; font-weight: bold; color: #2b5b84;")
        self.lbl_datos.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(self.lbl_instrucciones)
        layout.addWidget(self.lbl_datos)
        self.setLayout(layout)

        # Timer a 20 Hz (cada 50 ms exactos) para empatar con la estación terrena
        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer.timeout.connect(self.muestrear_y_enviar)
        self.timer.start(50)

    def wheelEvent(self, event):
        paso = event.angleDelta().y() / 24.0
        self.yaw = round((self.yaw + paso) % 360.0, 2)

    def muestrear_y_enviar(self):
        # 1. Leer posición del ratón para Pitch y Roll
        pos_local = self.mapFromGlobal(QCursor.pos())
        ancho = max(1, self.width())
        alto = max(1, self.height())

        if 0 <= pos_local.x() <= ancho and 0 <= pos_local.y() <= alto:
            target_roll = ((pos_local.x() / ancho) * 180.0) - 90.0
            target_pitch = (((alto - pos_local.y()) / alto) * 170.0) - 85.0

            self.roll += (target_roll - self.roll) * 0.35
            self.pitch += (target_pitch - self.pitch) * 0.35

        # 2. Generar datos simulados de vuelo
        alt = 500.0 * math.sin(self.t) + 500.0 
        vel = 50.0 * math.cos(self.t)
        ax = random.uniform(-0.5, 0.5)
        ay = random.uniform(-0.5, 0.5)
        az = 9.81 + random.uniform(-0.2, 0.2)
        lat = 19.7027 + random.uniform(-0.0001, 0.0001)
        lon = -101.1923 + random.uniform(-0.0001, 0.0001)
        self.t += 0.05

        # 3. Empaquetar los 10 flotantes en binario (42 bytes totales)
        if self.ser and self.ser.is_open:
            payload = struct.pack('<10f', alt, vel, ax, ay, az, lat, lon, self.pitch, self.roll, self.yaw)
            checksum = bytes([sum(payload) % 256])
            try:
                self.ser.write(b'\xAA' + payload + checksum)
            except Exception:
                pass

        # 4. Actualizar etiqueta visual
        self.lbl_datos.setText(f"Pitch: {self.pitch:.1f}° | Roll: {self.roll:.1f}° | Yaw: {self.yaw:.1f}°")

    def closeEvent(self, event):
        self.timer.stop()
        if self.ser and self.ser.is_open:
            self.ser.close()
        super().closeEvent(event)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ventana = SimuladorTelemetria()
    ventana.show()
    sys.exit(app.exec())