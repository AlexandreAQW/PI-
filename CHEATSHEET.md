# 🚀 Aide-mémoire rapide (Cheat Sheet)

## ⚡ Démarrage ultra-rapide (3 commandes)

```bash
# 1. Téléverser arduino_ble_sensors.ino sur l'Arduino

# 2. Installer Python dependencies
pip install bleak

# 3. Lancer
python pc_ble_receiver.py
```

## 🔌 Câblage PRES02

| PRES02 | Arduino |
|--------|---------|
| 🔴 Rouge | 3.3V |
| ⚫ Noir | GND |
| 🟡 Jaune | A0 |

⚠️ **IMPORTANT**: Pas de charge sur capteur au démarrage!

## 📟 Commandes Python

```bash
# Affichage terminal
python pc_ble_receiver.py

# Graphiques temps réel
python pc_ble_visualizer.py

# Enregistrement CSV
python pc_ble_logger.py
```

## 🐛 Debug Arduino

```cpp
// Moniteur série 9600 baud
Serial.begin(9600);

// Vérifier PRES02
Serial.println(analogRead(A0));  // 0-4095

// Vérifier BLE
Serial.println(BLE.address());
```

## 🔧 Paramètres à modifier

### Fréquence d'envoi (Arduino ligne ~180)
```cpp
delay(100);  // 10 Hz (défaut)
delay(50);   // 20 Hz (rapide)
delay(500);  // 2 Hz (lent)
```

### Calibration PRES02 (Arduino ligne ~36)
```cpp
float calibrationFactor = 1.0;  // Par défaut
float calibrationFactor = 1.176; // Si calibré
```

### Nom BLE (Arduino ligne ~73)
```cpp
BLE.setLocalName("Arduino_Sensors");
```

### Timeout scan (Python ligne ~30)
```python
devices = await BleakScanner.discover(timeout=10.0)
```

## 📊 UUID BLE (pour référence)

| Élément | UUID |
|---------|------|
| Service | `19b10000-e8f2-537e-4f6c-d104768a1214` |
| Accéléromètre | `19b10001-...` |
| Lumière | `19b10002-...` |
| Son | `19b10003-...` |
| Force | `19b10004-...` |

## 🔍 Dépannage express

### Arduino non trouvé
```bash
# Vérifier Bluetooth PC
# Windows: Paramètres > Bluetooth activé

# Tester avec app mobile "nRF Connect"
```

### PRES02 ne répond pas
```cpp
// Test dans Arduino
void loop() {
  Serial.println(analogRead(A0));
  delay(100);
}
```

### Python: Module non trouvé
```bash
pip install --upgrade bleak matplotlib numpy pandas
```

### Connexion BLE échoue
```python
# Augmenter timeout
await BleakScanner.discover(timeout=20.0)

# Redémarrer Arduino
# Rapprocher PC et Arduino
```

## 📈 Valeurs typiques

| Capteur | Plage | Unité |
|---------|-------|-------|
| Accel X,Y,Z | -4 à +4 | g |
| Lumière | 0-65535 | lux |
| Son | 0-30000 | amplitude |
| Force | 0-2 | kg |

## 🎯 Pins Arduino disponibles

| Type | Pins libres |
|------|-------------|
| Analogiques | A1-A7 |
| Digitaux | D2-D13 |
| I2C | SDA(A4), SCL(A5) |
| SPI | MISO, MOSI, SCK |

## 💾 Format CSV (logger)

```csv
timestamp,accel_x,accel_y,accel_z,light,sound,weight
2025-01-15T10:30:45,0.05,-0.02,0.98,245,125.5,0.542
```

## 🔄 Workflow typique

```
1. Câbler PRES02 (3 fils)
2. Téléverser code Arduino
3. Vérifier moniteur série
4. Installer bleak Python
5. Lancer receiver Python
6. Visualiser/Enregistrer
```

## 📝 Code snippets utiles

### Arduino: Filtre simple
```cpp
float filtered = 0.8 * filtered + 0.2 * newValue;
```

### Arduino: Seuil detection
```cpp
if (forceKg > 0.1) {
  Serial.println("Objet détecté!");
}
```

### Python: Sauvegarder timestamp
```python
from datetime import datetime
timestamp = datetime.now().isoformat()
```

### Python: Lire CSV
```python
import pandas as pd
df = pd.read_csv('sensor_data.csv')
print(df.describe())
```

## 🆘 Contacts Support

| Problème | Ressource |
|----------|-----------|
| Démarrage | QUICKSTART.md |
| Câblage | SCHEMA_CABLAGE.md |
| PRES02 | GUIDE_PRES02.md |
| Complet | README_BLE.md |

## 🎓 Liens utiles

- Arduino IDE: https://arduino.cc/software
- Python: https://python.org
- Bleak: https://github.com/hbldh/bleak
- BLE Tutorial: https://learn.adafruit.com/introduction-to-bluetooth-low-energy

## ⚙️ Configurations communes

### Mode économie (1 Hz)
```cpp
delay(1000);  // Arduino
```

### Mode haute fréquence (50 Hz)
```cpp
delay(20);  // Arduino
```

### Filtrage agressif
```cpp
float alpha = 0.05;  // Plus lissé
filtered = alpha * new + (1-alpha) * filtered;
```

### Multi-averaging
```cpp
int sum = 0;
for(int i=0; i<10; i++) sum += analogRead(A0);
int avg = sum / 10;
```

## 🧪 Tests de base

### 1. Test BLE
```python
# Lister tous les devices BLE
python -m bleak scan
```

### 2. Test PRES02
```cpp
// Moniteur série: doit varier 0-4095
Serial.println(analogRead(A0));
```

### 3. Test IMU
```cpp
if (IMU.accelerationAvailable()) {
  Serial.println("IMU OK");
}
```

### 4. Test lumière
```cpp
if (APDS.colorAvailable()) {
  Serial.println("APDS OK");
}
```

## 📞 Checklist avant usage

- [ ] PRES02 câblé (3 fils)
- [ ] Code Arduino téléversé
- [ ] Moniteur série OK (9600 baud)
- [ ] Bluetooth PC activé
- [ ] Python + bleak installés
- [ ] Arduino < 5m du PC
- [ ] Aucune charge sur PRES02 au boot

## 🎯 Objectifs du projet

✅ Communication BLE Arduino ↔ PC
✅ Lecture 4 capteurs simultanée
✅ Affichage temps réel
✅ Enregistrement données
✅ Visualisation graphique

---

**Temps total**: 15 minutes
**Niveau**: Débutant-Intermédiaire

**GO! 🚀**
