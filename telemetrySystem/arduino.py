import serial
import time
from PyQt6.QtCore import pyqtSignal, QThread
import struct

PUERTO = 'COM2'  

class multihilo(QThread):
    data_signal = pyqtSignal(tuple)

    def __init__(self):
        super().__init__()
        self.checador = False
        self.arduino = None

        try:
            self.arduino = serial.Serial(PUERTO, 115200, timeout=0.1, dsrdtr=False, rtscts=False)
            self.arduino.reset_input_buffer()
            self.checador = True
        except Exception as e:
            print(f"\nError al conectar con {PUERTO}: {e}")
            print("Verifica que el puerto sea correcto y el Monitor Serie esté CERRADO.")

    def run(self):
        # Purga UNA sola vez al arrancar el hilo para tirar basura vieja
        if self.arduino and self.arduino.is_open:
            self.arduino.reset_input_buffer()

        while self.checador:
            try:
                if self.arduino and self.arduino.is_open and self.arduino.in_waiting >= 42:
                    # Busca la cabecera 0xAA byte por byte sin dormir entre descartes
                    if self.arduino.read(1) == b'\xaa':
                        linea2 = self.arduino.read(41)
                        if len(linea2) == 41 and (sum(linea2[0:40]) % 256) == linea2[40]:
                            valores = struct.unpack('<10f', linea2[0:40])
                            self.data_signal.emit(valores)
                    else:
                        continue
            except Exception as e:
                if self.checador:
                    print(f"Error serial: {e}")
                break

            time.sleep(0.005)

    def detener(self):
        self.checador = False
        self.wait(500) # Espera a que termine el ciclo actual antes de cerrar el puerto
        if self.arduino is not None and self.arduino.is_open:
            self.arduino.close()

    def send_command(self, pin, estado):
        if self.arduino is not None and self.arduino.is_open:
            self.arduino.write((f"{pin}:{estado}\n").encode())
            self.arduino.flush()