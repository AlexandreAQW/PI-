"""
Interface graphique pour visualiser les données en temps réel
Nécessite: pip install bleak matplotlib numpy
"""

import asyncio
import struct
from bleak import BleakClient, BleakScanner
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from collections import deque
import numpy as np
from datetime import datetime

# UUID du service et des caractéristiques
SERVICE_UUID = "19b10000-e8f2-537e-4f6c-d104768a1214"
ACCEL_CHAR_UUID = "19b10001-e8f2-537e-4f6c-d104768a1214"
LIGHT_CHAR_UUID = "19b10002-e8f2-537e-4f6c-d104768a1214"
SOUND_CHAR_UUID = "19b10003-e8f2-537e-4f6c-d104768a1214"
WEIGHT_CHAR_UUID = "19b10004-e8f2-537e-4f6c-d104768a1214"

class SensorDataVisualizer:
    def __init__(self, max_points=100):
        self.max_points = max_points
        self.device_name = "Arduino_Sensors"
        self.client = None
        self.connected = False

        # Files de données pour chaque capteur
        self.accel_x = deque(maxlen=max_points)
        self.accel_y = deque(maxlen=max_points)
        self.accel_z = deque(maxlen=max_points)
        self.light_data = deque(maxlen=max_points)
        self.sound_data = deque(maxlen=max_points)
        self.weight_data = deque(maxlen=max_points)
        self.timestamps = deque(maxlen=max_points)

        # Initialiser avec des zéros
        for _ in range(max_points):
            self.accel_x.append(0)
            self.accel_y.append(0)
            self.accel_z.append(0)
            self.light_data.append(0)
            self.sound_data.append(0)
            self.weight_data.append(0)

    async def find_arduino(self):
        """Recherche l'Arduino par son nom"""
        print("Recherche de l'Arduino...")
        devices = await BleakScanner.discover(timeout=10.0)

        for device in devices:
            if device.name and self.device_name in device.name:
                print(f"Arduino trouvé: {device.name} ({device.address})")
                return device.address

        print("Arduino non trouvé")
        return None

    def accel_callback(self, sender, data):
        """Callback pour les données de l'accéléromètre"""
        x, y, z = struct.unpack('fff', data)
        self.accel_x.append(x)
        self.accel_y.append(y)
        self.accel_z.append(z)

    def light_callback(self, sender, data):
        """Callback pour les données de lumière"""
        light_level = struct.unpack('i', data)[0]
        self.light_data.append(light_level)

    def sound_callback(self, sender, data):
        """Callback pour les données sonores"""
        sound_level = struct.unpack('f', data)[0]
        self.sound_data.append(sound_level)

    def weight_callback(self, sender, data):
        """Callback pour les données de poids"""
        weight = struct.unpack('f', data)[0]
        self.weight_data.append(weight)

    async def connect(self):
        """Connexion à l'Arduino"""
        address = await self.find_arduino()

        if not address:
            print("Impossible de trouver l'Arduino")
            return False

        try:
            self.client = BleakClient(address)
            await self.client.connect()
            print(f"Connecté à {address}")

            # S'abonner aux notifications
            await self.client.start_notify(ACCEL_CHAR_UUID, self.accel_callback)
            await self.client.start_notify(LIGHT_CHAR_UUID, self.light_callback)
            await self.client.start_notify(SOUND_CHAR_UUID, self.sound_callback)
            await self.client.start_notify(WEIGHT_CHAR_UUID, self.weight_callback)

            self.connected = True
            print("Abonné à tous les capteurs")
            return True

        except Exception as e:
            print(f"Erreur de connexion: {e}")
            return False

    async def disconnect(self):
        """Déconnexion de l'Arduino"""
        if self.client and self.connected:
            try:
                await self.client.stop_notify(ACCEL_CHAR_UUID)
                await self.client.stop_notify(LIGHT_CHAR_UUID)
                await self.client.stop_notify(SOUND_CHAR_UUID)
                await self.client.stop_notify(WEIGHT_CHAR_UUID)
                await self.client.disconnect()
                print("Déconnecté")
            except:
                pass
            self.connected = False

    def create_plots(self):
        """Créer l'interface graphique"""
        self.fig, self.axes = plt.subplots(2, 2, figsize=(12, 8))
        self.fig.suptitle('Données des capteurs Arduino en temps réel', fontsize=16)

        # Configuration des sous-graphiques
        self.axes[0, 0].set_title('Accéléromètre')
        self.axes[0, 0].set_xlabel('Temps')
        self.axes[0, 0].set_ylabel('Accélération (g)')
        self.axes[0, 0].grid(True)

        self.axes[0, 1].set_title('Lumière')
        self.axes[0, 1].set_xlabel('Temps')
        self.axes[0, 1].set_ylabel('Niveau')
        self.axes[0, 1].grid(True)

        self.axes[1, 0].set_title('Son')
        self.axes[1, 0].set_xlabel('Temps')
        self.axes[1, 0].set_ylabel('Niveau sonore')
        self.axes[1, 0].grid(True)

        self.axes[1, 1].set_title('Poids')
        self.axes[1, 1].set_xlabel('Temps')
        self.axes[1, 1].set_ylabel('Poids (kg)')
        self.axes[1, 1].grid(True)

        plt.tight_layout()

    def update_plots(self, frame):
        """Mise à jour des graphiques"""
        if not self.connected:
            return

        x = range(len(self.accel_x))

        # Effacer et redessiner chaque graphique
        for ax in self.axes.flat:
            ax.clear()

        # Accéléromètre
        self.axes[0, 0].plot(x, list(self.accel_x), 'r-', label='X', linewidth=1)
        self.axes[0, 0].plot(x, list(self.accel_y), 'g-', label='Y', linewidth=1)
        self.axes[0, 0].plot(x, list(self.accel_z), 'b-', label='Z', linewidth=1)
        self.axes[0, 0].set_title('Accéléromètre')
        self.axes[0, 0].set_ylabel('Accélération (g)')
        self.axes[0, 0].legend(loc='upper right')
        self.axes[0, 0].grid(True)

        # Lumière
        self.axes[0, 1].plot(x, list(self.light_data), 'orange', linewidth=2)
        self.axes[0, 1].set_title('Lumière')
        self.axes[0, 1].set_ylabel('Niveau')
        self.axes[0, 1].grid(True)
        self.axes[0, 1].fill_between(x, list(self.light_data), alpha=0.3, color='orange')

        # Son
        self.axes[1, 0].plot(x, list(self.sound_data), 'purple', linewidth=2)
        self.axes[1, 0].set_title('Son')
        self.axes[1, 0].set_ylabel('Niveau sonore')
        self.axes[1, 0].grid(True)

        # Poids
        self.axes[1, 1].plot(x, list(self.weight_data), 'brown', linewidth=2)
        self.axes[1, 1].set_title('Poids')
        self.axes[1, 1].set_ylabel('Poids (kg)')
        self.axes[1, 1].grid(True)

        # Afficher les valeurs actuelles
        if len(self.accel_x) > 0:
            accel_text = f"X:{self.accel_x[-1]:.2f} Y:{self.accel_y[-1]:.2f} Z:{self.accel_z[-1]:.2f}"
            self.axes[0, 0].text(0.02, 0.98, accel_text, transform=self.axes[0, 0].transAxes,
                                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

            light_text = f"Lumière: {self.light_data[-1]}"
            self.axes[0, 1].text(0.02, 0.98, light_text, transform=self.axes[0, 1].transAxes,
                                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

            sound_text = f"Son: {self.sound_data[-1]:.2f}"
            self.axes[1, 0].text(0.02, 0.98, sound_text, transform=self.axes[1, 0].transAxes,
                                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

            weight_text = f"Poids: {self.weight_data[-1]:.2f} kg"
            self.axes[1, 1].text(0.02, 0.98, weight_text, transform=self.axes[1, 1].transAxes,
                                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    async def run_visualization(self):
        """Lancer la visualisation"""
        connected = await self.connect()

        if not connected:
            print("Impossible de se connecter à l'Arduino")
            return

        self.create_plots()

        # Garder une référence d'animation pour éviter le GC
        self.ani = FuncAnimation(
            self.fig, self.update_plots, interval=100, cache_frame_data=False
        )

        # Fenêtre non bloquante
        plt.show(block=False)

        try:
            # Tant que la fenêtre existe, on laisse tourner UI + asyncio
            while plt.fignum_exists(self.fig.number):
                plt.pause(0.05)
                await asyncio.sleep(0.05)
        except KeyboardInterrupt:
            print("\nArrêt...")
        finally:
            await self.disconnect()
            plt.close(self.fig)


async def main():
    print("=== Visualisateur de données Arduino ===")
    print("Assurez-vous que l'Arduino est allumé et à proximité\n")

    visualizer = SensorDataVisualizer(max_points=100)

    try:
        await visualizer.run_visualization()
    except Exception as e:
        print(f"Erreur: {e}")
        if visualizer.connected:
            await visualizer.disconnect()


if __name__ == "__main__":
    asyncio.run(main())