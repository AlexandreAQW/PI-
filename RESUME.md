# 📋 Récapitulatif du projet - Communication BLE Arduino/PC

## ✅ Système créé

Communication **Bluetooth Low Energy (BLE)** entre:
- **Arduino Nano 33 BLE Sense Rev2** (émetteur)
- **PC Windows** (récepteur)

## 🔧 Capteurs utilisés

### Intégrés à l'Arduino
1. **BMI270** - Accéléromètre 3 axes (X, Y, Z)
2. **APDS9960** - Capteur de lumière ambiante
3. **MP34DT06JTR** - Microphone (niveau sonore)

### Externe à connecter
4. **PRES02 (JOY-IT)** - Capteur de force 2kg (FSR)

## 📦 Fichiers créés

| Fichier | Type | Description |
|---------|------|-------------|
| `arduino_ble_sensors.ino` | Arduino | Code principal pour Arduino |
| `pc_ble_receiver.py` | Python | Réception simple en terminal |
| `pc_ble_visualizer.py` | Python | Visualisation graphique temps réel |
| `pc_ble_logger.py` | Python | Enregistrement dans CSV |
| `QUICKSTART.md` | Doc | Démarrage rapide (10 min) |
| `README_BLE.md` | Doc | Documentation complète |
| `GUIDE_PRES02.md` | Doc | Guide capteur PRES02 détaillé |
| `SCHEMA_CABLAGE.md` | Doc | Schémas de câblage complets |
| `requirements.txt` | Config | Dépendances Python |

## 🔌 Câblage PRES02 (3 fils)

```
PRES02          Arduino
Rouge    →      3.3V
Noir     →      GND
Jaune    →      A0
```

## 🚀 Installation rapide

### Arduino (5 min)
1. Installer Arduino IDE 2.0+
2. Installer "Arduino Mbed OS Nano Boards"
3. Ouvrir `arduino_ble_sensors.ino`
4. Connecter PRES02 sur A0, 3.3V, GND
5. **Important**: Ne pas mettre de charge sur le capteur au démarrage!
6. Téléverser le code (Ctrl+U)

### PC Python (2 min)
```bash
pip install bleak matplotlib numpy pandas
```

### Lancer (10 sec)
```bash
# Option 1: Terminal simple
python pc_ble_receiver.py

# Option 2: Graphiques
python pc_ble_visualizer.py

# Option 3: Enregistrement
python pc_ble_logger.py
```

## 📡 Protocole BLE

### Service UUID
`19b10000-e8f2-537e-4f6c-d104768a1214`

### Caractéristiques

| Capteur | UUID | Taille | Format |
|---------|------|--------|--------|
| Accéléromètre | `0x1001` | 12 bytes | 3 floats (X,Y,Z) |
| Lumière | `0x1002` | 4 bytes | 1 int |
| Son | `0x1003` | 4 bytes | 1 float |
| Force | `0x1004` | 4 bytes | 1 float |

## 🎯 Utilisation du PRES02

### Calibration automatique
Le capteur se calibre automatiquement au démarrage:
1. Ne mettez **aucune charge** sur le capteur
2. Attendez 2 secondes
3. La valeur zéro est enregistrée

### Calibration manuelle (optionnelle)
Pour améliorer la précision:
1. Placer un poids connu (ex: 1 kg)
2. Lire la valeur mesurée (ex: 0.85 kg)
3. Calculer: `facteur = 1.00 / 0.85 = 1.176`
4. Modifier dans le code ligne 36:
   ```cpp
   float calibrationFactor = 1.176;
   ```
5. Retéléverser

### Plage de mesure
- **Minimum**: 0 kg
- **Maximum**: 2 kg
- **Résolution**: ~0.5 gramme (théorique)
- **Précision**: ±20-50 grammes (pratique)

## 📊 Exemple de sortie

```
=== Récepteur BLE Arduino ===
Recherche de l'Arduino...
Arduino trouvé: Arduino_Sensors (C4:DE:E2:XX:XX:XX)
Connecté

Accéléromètre - X: 0.05, Y: -0.02, Z: 0.98
Lumière: 245
Niveau sonore: 125.50
Force: 0.542 kg
```

## 🔍 Dépannage rapide

### Arduino non trouvé
- ✓ Bluetooth activé sur PC
- ✓ Arduino à moins de 10m
- ✓ Redémarrer l'Arduino
- ✓ Vérifier moniteur série (9600 baud)

### Capteur PRES02 à zéro
- ✓ Vérifier les 3 connexions
- ✓ Tester avec multimètre (résistance variable)
- ✓ Vérifier `analogRead(A0)` dans moniteur série

### Valeurs instables
- ✓ Stabiliser mécaniquement
- ✓ Activer filtrage (voir GUIDE_PRES02.md)
- ✓ Éloigner des sources électromagnétiques

## 📚 Documentation

| Question | Fichier |
|----------|---------|
| Comment démarrer rapidement? | QUICKSTART.md |
| Comment ça marche en détail? | README_BLE.md |
| Comment câbler le PRES02? | GUIDE_PRES02.md ou SCHEMA_CABLAGE.md |
| Schémas complets? | SCHEMA_CABLAGE.md |
| Problème de calibration? | GUIDE_PRES02.md (section Calibration) |
| Filtrage des données? | GUIDE_PRES02.md (section Filtrage) |

## 🔄 Flux de données complet

```
Capteurs Arduino ──> BLE ──> PC Python ──> Affichage/Enregistrement

1. PRES02 (A0) ─┐
2. BMI270      ─┤
3. APDS9960    ─┼─> Arduino ─> BLE ─> PC ─┬─> Terminal
4. Micro PDM   ─┘                          ├─> Graphiques
                                           └─> Fichier CSV
```

## ⚡ Performance

- **Fréquence d'échantillonnage**: 10 Hz (10 mesures/seconde)
- **Latence BLE**: ~50-100 ms
- **Portée BLE**: 1-10 mètres
- **Autonomie** (batterie 1000mAh): ~33 heures

## 💡 Personnalisation

### Changer la fréquence
Dans `arduino_ble_sensors.ino`:
```cpp
delay(100);  // 100ms = 10Hz
delay(50);   // 50ms = 20Hz
delay(200);  // 200ms = 5Hz
```

### Changer le nom BLE
Arduino:
```cpp
BLE.setLocalName("MonArduino");
```
Python:
```python
self.device_name = "MonArduino"
```

### Ajouter un filtrage
Voir GUIDE_PRES02.md section "Filtrage des données"

## 🎓 Concepts clés

### Bluetooth Low Energy (BLE)
- Consommation réduite vs Bluetooth classique
- Portée: 10m typique
- Services et caractéristiques (GATT)
- Notifications push automatiques

### Force Sensing Resistor (FSR)
- Résistance variable selon la force
- Sortie analogique
- Simple mais moins précis que load cell
- Idéal pour prototypage

### ADC (Analog to Digital Converter)
- 12 bits = 4096 niveaux
- Référence 3.3V sur Arduino Nano 33 BLE
- Conversion: valeur ADC → voltage → force

## ✨ Améliorations possibles

1. **Interface web** via WiFi (nécessite autre carte)
2. **Filtrage adaptatif** des données
3. **Détection d'événements** (seuils, pics)
4. **Apprentissage machine** sur les patterns
5. **Stockage local** sur carte SD
6. **Multi-capteurs PRES02** (A1, A2, etc.)
7. **Envoi vers cloud** (MQTT, HTTP)

## 📞 Support

### En cas de problème

1. **Lire la doc**: QUICKSTART.md puis README_BLE.md
2. **Vérifier le câblage**: SCHEMA_CABLAGE.md
3. **Moniteur série**: Ouvrir à 9600 baud pour debug
4. **Python verbose**: Ajouter des `print()` pour déboguer

### Ressources utiles
- [Arduino BLE Library](https://www.arduino.cc/reference/en/libraries/arduinoble/)
- [Python Bleak](https://bleak.readthedocs.io/)
- [PRES02 JOY-IT](https://joy-it.net/en/products/SEN-PRES02)

## 🎉 Résultat final

Vous avez maintenant un système complet capable de:
- ✅ Lire 4 capteurs simultanément
- ✅ Transmettre sans fil via BLE
- ✅ Afficher en temps réel
- ✅ Visualiser graphiquement
- ✅ Enregistrer pour analyse

**Temps de mise en route**: ~15 minutes
**Coût matériel**: ~40-50€ (Arduino + PRES02)
**Difficulté**: Débutant-Intermédiaire

---

**Bon projet! 🚀**

Pour démarrer maintenant: ouvrez **QUICKSTART.md**
