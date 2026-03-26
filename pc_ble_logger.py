"""
Script pour enregistrer les données BLE dans un fichier CSV
Nécessite: pip install bleak pandas
"""

import asyncio
import struct
from bleak import BleakClient, BleakScanner
import pandas as pd
from datetime import datetime
import signal
import sys

# UUID du service et des caractéristiques
SERVICE_UUID = "19b10000-e8f2-537e-4f6c-d104768a1214"
ACCEL_CHAR_UUID = "19b10001-e8f2-537e-4f6c-d104768a1214"
LIGHT_CHAR_UUID = "19b10002-e8f2-537e-4f6c-d104768a1214"
SOUND_CHAR_UUID = "19b10003-e8f2-537e-4f6c-d104768a1214"
WEIGHT_CHAR_UUID = "19b10004-e8f2-537e-4f6c-d104768a1214"

class DataLogger:
    def __init__(self, filename=None):
        self.device_name = "Arduino_Sensors"
        self.client = None
        self.data_buffer = []

        # Nom de fichier basé sur la date si non spécifié
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.filename = f"sensor_data_{timestamp}.csv"
        else:
            self.filename = filename

        print(f"Les données seront enregistrées dans: {self.filename}")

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

    def create_data_entry(self):
        """Créer une nouvelle entrée de données avec timestamp"""
        return {
            'timestamp': datetime.now().isoformat(),
            'accel_x': None,
            'accel_y': None,
            'accel_z': None,
            'light': None,
            'sound': None,
            'weight': None
        }

    def accel_callback(self, sender, data):
        """Callback pour les données de l'accéléromètre"""
        x, y, z = struct.unpack('fff', data)
        entry = self.create_data_entry()
        entry.update({'accel_x': x, 'accel_y': y, 'accel_z': z})
        self.data_buffer.append(entry)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Accel - X: {x:.2f}, Y: {y:.2f}, Z: {z:.2f}")

    def light_callback(self, sender, data):
        """Callback pour les données de lumière"""
        light_level = struct.unpack('i', data)[0]
        entry = self.create_data_entry()
        entry['light'] = light_level
        self.data_buffer.append(entry)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Lumière: {light_level}")

    def sound_callback(self, sender, data):
        """Callback pour les données sonores"""
        sound_level = struct.unpack('f', data)[0]
        entry = self.create_data_entry()
        entry['sound'] = sound_level
        self.data_buffer.append(entry)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Son: {sound_level:.2f}")

    def weight_callback(self, sender, data):
        """Callback pour les données de poids"""
        weight = struct.unpack('f', data)[0]
        entry = self.create_data_entry()
        entry['weight'] = weight
        self.data_buffer.append(entry)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Poids: {weight:.2f} kg")

    def save_to_csv(self):
        """Sauvegarder les données dans un fichier CSV"""
        if not self.data_buffer:
            print("Aucune donnée à enregistrer")
            return

        df = pd.DataFrame(self.data_buffer)

        # Grouper par timestamp et prendre la première valeur non-null de chaque colonne
        df_grouped = df.groupby('timestamp').first().reset_index()

        try:
            # Ajouter aux données existantes ou créer un nouveau fichier
            try:
                existing_df = pd.read_csv(self.filename)
                df_combined = pd.concat([existing_df, df_grouped], ignore_index=True)
                df_combined.to_csv(self.filename, index=False)
            except FileNotFoundError:
                df_grouped.to_csv(self.filename, index=False)

            print(f"\n{len(df_grouped)} entrées sauvegardées dans {self.filename}")
            self.data_buffer.clear()
        except Exception as e:
            print(f"Erreur lors de la sauvegarde: {e}")

    async def connect_and_log(self):
        """Connexion à l'Arduino et enregistrement des données"""
        address = await self.find_arduino()

        if not address:
            print("Impossible de trouver l'Arduino")
            return

        async with BleakClient(address) as client:
            self.client = client
            print(f"Connecté à {address}")

            # S'abonner aux notifications
            try:
                await client.start_notify(ACCEL_CHAR_UUID, self.accel_callback)
                await client.start_notify(LIGHT_CHAR_UUID, self.light_callback)
                await client.start_notify(SOUND_CHAR_UUID, self.sound_callback)
                await client.start_notify(WEIGHT_CHAR_UUID, self.weight_callback)
                print("Abonné à tous les capteurs")
            except Exception as e:
                print(f"Erreur lors de l'abonnement: {e}")
                return

            print("\n=== Enregistrement des données (Ctrl+C pour arrêter) ===\n")

            # Sauvegarder périodiquement
            save_interval = 10  # Sauvegarder toutes les 10 secondes
            counter = 0

            try:
                while True:
                    await asyncio.sleep(1)
                    counter += 1

                    # Sauvegarder périodiquement
                    if counter >= save_interval:
                        self.save_to_csv()
                        counter = 0

            except KeyboardInterrupt:
                print("\n\nArrêt de l'enregistrement...")
                self.save_to_csv()  # Sauvegarder les dernières données

            # Se désabonner
            try:
                await client.stop_notify(ACCEL_CHAR_UUID)
                await client.stop_notify(LIGHT_CHAR_UUID)
                await client.stop_notify(SOUND_CHAR_UUID)
                await client.stop_notify(WEIGHT_CHAR_UUID)
            except:
                pass

async def main():
    print("=== Enregistreur de données Arduino ===")
    print("Les données seront enregistrées dans un fichier CSV\n")

    # Demander un nom de fichier personnalisé (optionnel)
    filename = input("Nom du fichier CSV (laisser vide pour générer automatiquement): ").strip()
    if not filename:
        filename = None
    elif not filename.endswith('.csv'):
        filename += '.csv'

    logger = DataLogger(filename)

    try:
        await logger.connect_and_log()
    except Exception as e:
        print(f"Erreur: {e}")
        logger.save_to_csv()  # Tenter de sauvegarder malgré l'erreur

if __name__ == "__main__":
    asyncio.run(main())
