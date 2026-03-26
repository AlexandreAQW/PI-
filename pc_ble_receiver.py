"""
Script Python pour recevoir les données BLE de l'Arduino Nano 33 BLE Sense Rev2
Nécessite: pip install bleak
"""

import asyncio
import struct
from bleak import BleakClient, BleakScanner

# UUID du service et des caractéristiques (doivent correspondre à l'Arduino)
SERVICE_UUID = "19b10000-e8f2-537e-4f6c-d104768a1214"
ACCEL_CHAR_UUID = "19b10001-e8f2-537e-4f6c-d104768a1214"
LIGHT_CHAR_UUID = "19b10002-e8f2-537e-4f6c-d104768a1214"
SOUND_CHAR_UUID = "19b10003-e8f2-537e-4f6c-d104768a1214"
WEIGHT_CHAR_UUID = "19b10004-e8f2-537e-4f6c-d104768a1214"

class ArduinoSensorReceiver:
    def __init__(self):
        self.client = None
        self.device_name = "Arduino_Sensors"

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
        # Décoder 3 floats (12 bytes)
        x, y, z = struct.unpack('fff', data)
        print(f"Accéléromètre - X: {x:.2f}, Y: {y:.2f}, Z: {z:.2f}")

    def light_callback(self, sender, data):
        """Callback pour les données de lumière"""
        # Décoder un int (4 bytes)
        light_level = struct.unpack('i', data)[0]
        print(f"Lumière: {light_level}")

    def sound_callback(self, sender, data):
        """Callback pour les données sonores"""
        # Décoder un float (4 bytes)
        sound_level = struct.unpack('f', data)[0]
        print(f"Niveau sonore: {sound_level:.2f}")

    def weight_callback(self, sender, data):
        """Callback pour les données de poids"""
        # Décoder un float (4 bytes)
        weight = struct.unpack('f', data)[0]
        print(f"Poids: {weight:.2f} kg")

    async def connect_and_receive(self):
        """Connexion à l'Arduino et réception des données"""
        address = await self.find_arduino()

        if not address:
            print("Impossible de trouver l'Arduino")
            return

        async with BleakClient(address) as client:
            self.client = client
            print(f"Connecté à {address}")

            # Vérifier si les services sont disponibles
            services = await client.get_services()
            print("\nServices disponibles:")
            for service in services:
                print(f"  - {service.uuid}")

            # S'abonner aux notifications des capteurs
            try:
                await client.start_notify(ACCEL_CHAR_UUID, self.accel_callback)
                print("Abonné aux données de l'accéléromètre")
            except Exception as e:
                print(f"Erreur accéléromètre: {e}")

            try:
                await client.start_notify(LIGHT_CHAR_UUID, self.light_callback)
                print("Abonné aux données de lumière")
            except Exception as e:
                print(f"Erreur lumière: {e}")

            try:
                await client.start_notify(SOUND_CHAR_UUID, self.sound_callback)
                print("Abonné aux données sonores")
            except Exception as e:
                print(f"Erreur son: {e}")

            try:
                await client.start_notify(WEIGHT_CHAR_UUID, self.weight_callback)
                print("Abonné aux données de poids")
            except Exception as e:
                print(f"Erreur poids: {e}")

            print("\n=== Réception des données (Ctrl+C pour arrêter) ===\n")

            # Garder la connexion active
            try:
                while True:
                    await asyncio.sleep(1)
            except KeyboardInterrupt:
                print("\nArrêt de la réception...")

            # Se désabonner
            try:
                await client.stop_notify(ACCEL_CHAR_UUID)
                await client.stop_notify(LIGHT_CHAR_UUID)
                await client.stop_notify(SOUND_CHAR_UUID)
                await client.stop_notify(WEIGHT_CHAR_UUID)
            except:
                pass

async def main():
    receiver = ArduinoSensorReceiver()
    await receiver.connect_and_receive()

if __name__ == "__main__":
    print("=== Récepteur BLE Arduino ===")
    print("Assurez-vous que l'Arduino est allumé et à proximité\n")
    asyncio.run(main())
