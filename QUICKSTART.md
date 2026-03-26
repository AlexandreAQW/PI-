# Démarrage Rapide - Communication BLE Arduino → PC

## 📋 Prérequis

- Arduino Nano 33 BLE Sense Rev2
- PC avec Bluetooth
- Arduino IDE 2.0+
- Python 3.8+

## ⚡ Installation Express

### 1. Arduino (5 minutes)

```bash
# Dans Arduino IDE:
# 1. Installer le support de carte: "Arduino Mbed OS Nano Boards"
# 2. Ouvrir: arduino_ble_sensors.ino
# 3. Téléverser sur la carte (Ctrl+U)
```

### 2. PC Python (2 minutes)

```bash
# Installer les dépendances
pip install -r requirements.txt

# OU manuellement:
pip install bleak matplotlib numpy pandas
```

## 🚀 Utilisation

### Option A: Réception simple (Terminal)

```bash
python pc_ble_receiver.py
```

Affiche les données en temps réel dans le terminal.

### Option B: Visualisation graphique

```bash
python pc_ble_visualizer.py
```

Affiche 4 graphiques en temps réel pour chaque capteur.

### Option C: Enregistrement CSV

```bash
python pc_ble_logger.py
```

Enregistre toutes les données dans un fichier CSV horodaté.

## 📁 Structure des fichiers

```
📦 Projet BLE Arduino
├── 🔧 arduino_ble_sensors.ino      # Code Arduino (capteurs → BLE)
├── 🐍 pc_ble_receiver.py           # Réception simple (terminal)
├── 📊 pc_ble_visualizer.py         # Visualisation graphique
├── 💾 pc_ble_logger.py             # Enregistrement CSV
├── 📋 requirements.txt             # Dépendances Python
├── 📖 README_BLE.md                # Documentation complète
├── ⚙️ GUIDE_POIDS_HX711.md         # Guide capteur de poids
└── 🚀 QUICKSTART.md                # Ce fichier
```

## 🔍 Capteurs disponibles

| Capteur | Type | Données |
|---------|------|---------|
| **Accéléromètre** | BMI270 | X, Y, Z (g) |
| **Lumière** | APDS9960 | Intensité (0-65535) |
| **Son** | MP34DT06JTR | Niveau (amplitude) |
| **Poids** | HX711* | Poids (kg) |

*Nécessite un module HX711 externe + cellule de charge (voir GUIDE_POIDS_HX711.md)

## ⚠️ Dépannage rapide

### Arduino non détecté?

```bash
# 1. Vérifier le Bluetooth PC activé
# 2. Redémarrer l'Arduino
# 3. Augmenter timeout dans le code Python:
#    await BleakScanner.discover(timeout=20.0)
```

### Erreur "No module named 'bleak'"?

```bash
pip install bleak
```

### Les graphiques ne s'affichent pas?

```bash
# Installer matplotlib
pip install matplotlib

# Sur Linux, installer aussi:
sudo apt-get install python3-tk
```

## 📊 Exemple de sortie

```
=== Récepteur BLE Arduino ===
Recherche de l'Arduino...
Arduino trouvé: Arduino_Sensors (C4:DE:E2:XX:XX:XX)
Connecté à C4:DE:E2:XX:XX:XX

=== Réception des données ===

Accéléromètre - X: 0.05, Y: -0.02, Z: 0.98
Lumière: 245
Niveau sonore: 125.50
Poids: 0.00 kg
```

## 🎯 Prochaines étapes

1. ✅ Tester la connexion de base
2. 📝 Adapter le code à vos besoins
3. ⚙️ Ajouter le capteur de poids (optionnel)
4. 📊 Créer votre propre visualisation
5. 🔬 Analyser les données enregistrées

## 💡 Astuces

- **Portée BLE**: ~10 mètres (ligne de vue)
- **Fréquence**: Ajuster le `delay()` dans Arduino (ligne 138)
- **Filtrage**: Ajouter moyenne mobile pour lisser les données
- **Économie d'énergie**: Réduire la fréquence d'envoi

## 🆘 Besoin d'aide?

1. Lire **README_BLE.md** pour la documentation complète
2. Vérifier le moniteur série Arduino (9600 bauds)
3. Tester avec un autre appareil BLE (smartphone + app "nRF Connect")

## 🔗 Ressources

- [Arduino BLE Library](https://www.arduino.cc/reference/en/libraries/arduinoble/)
- [Bleak Documentation](https://bleak.readthedocs.io/)
- [Arduino Nano 33 BLE Docs](https://docs.arduino.cc/hardware/nano-33-ble-sense-rev2)

---

**Temps de mise en route total**: ~10 minutes ⏱️

Bonne chance! 🚀
