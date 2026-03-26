# Communication BLE entre Arduino Nano 33 BLE Sense Rev2 et PC

## Matériel nécessaire

1. **Arduino Nano 33 BLE Sense Rev2**
2. **PC avec Bluetooth** (Windows/Linux/Mac)
3. **Câble USB** pour programmer l'Arduino
4. **Capteur de force PRES02 2kg (JOY-IT)** pour mesurer la pression/poids

## Capteurs intégrés et externes

### Intégrés à l'Arduino Nano 33 BLE Sense Rev2

- **BMI270**: Accéléromètre et gyroscope
- **APDS9960**: Capteur de lumière, couleur et proximité
- **MP34DT06JTR**: Microphone numérique

### Externe à connecter

- **PRES02 (JOY-IT)**: Capteur de force FSR 2kg (sortie analogique)

## Installation

### Côté Arduino

1. **Installer Arduino IDE** (version 2.0 ou supérieure)
   - Télécharger depuis: https://www.arduino.cc/en/software

2. **Installer le support de la carte**
   - Ouvrir Arduino IDE
   - Aller dans `Outils > Gestionnaire de cartes`
   - Chercher "Arduino Mbed OS Nano Boards"
   - Installer la dernière version

3. **Installer les bibliothèques nécessaires**
   - Aller dans `Outils > Gérer les bibliothèques`
   - Installer les bibliothèques suivantes:
     - `ArduinoBLE`
     - `Arduino_BMI270_BMM150`
     - `Arduino_APDS9960`
     - Ces bibliothèques sont déjà incluses dans le package Mbed OS Nano Boards

4. **Téléverser le code**
   - Ouvrir le fichier `arduino_ble_sensors.ino`
   - Sélectionner la carte: `Outils > Type de carte > Arduino Nano 33 BLE`
   - Sélectionner le port COM approprié
   - Cliquer sur "Téléverser"

### Côté PC (Python)

1. **Installer Python 3.8+**
   - Télécharger depuis: https://www.python.org/downloads/

2. **Installer la bibliothèque Bleak**
   ```bash
   pip install bleak
   ```

3. **Vérifier que le Bluetooth est activé sur votre PC**

## Utilisation

### 1. Démarrer l'Arduino

1. Brancher l'Arduino via USB ou alimenter par batterie
2. L'Arduino va automatiquement commencer à diffuser son signal BLE
3. Ouvrir le moniteur série (9600 bauds) pour voir les logs

Vous devriez voir:
```
Initialisation des capteurs...
IMU initialisé
Capteur de lumière initialisé
Microphone initialisé
BLE en attente de connexion...
```

### 2. Lancer le script Python sur le PC

```bash
python pc_ble_receiver.py
```

Le script va:
1. Rechercher l'Arduino par son nom ("Arduino_Sensors")
2. Se connecter automatiquement
3. S'abonner aux notifications de tous les capteurs
4. Afficher les données en temps réel

### 3. Visualisation des données

Les données s'affichent dans le terminal:
```
Accéléromètre - X: 0.05, Y: -0.02, Z: 0.98
Lumière: 245
Niveau sonore: 125.50
Poids: 0.00 kg
```

## Installation du capteur de force PRES02

### Matériel
- **Capteur PRES02** 2kg de JOY-IT (FSR - Force Sensing Resistor)

### Câblage PRES02 vers Arduino

```
PRES02          Arduino Nano 33 BLE
Rouge    →      3.3V
Noir     →      GND
Jaune    →      A0 (pin analogique)
```

### Configuration

Le code fourni est déjà configuré pour le PRES02. Le capteur se calibre automatiquement au démarrage.

**Important**:
1. Ne placez **aucune charge** sur le capteur lors du démarrage
2. Attendez 2 secondes pour la calibration automatique
3. Le capteur est prêt à mesurer de 0 à 2kg

### Calibration fine (optionnel)

Pour améliorer la précision :

1. Placer un poids connu (ex: 1kg)
2. Noter la valeur affichée dans le moniteur série
3. Calculer : `facteur = poids_réel / poids_mesuré`
4. Modifier dans le code Arduino ligne ~36:
   ```cpp
   float calibrationFactor = 1.176;  // Votre valeur
   ```

**Guide complet**: Voir `GUIDE_PRES02.md` pour câblage détaillé, calibration avancée, filtrage et dépannage.

## Dépannage

### L'Arduino n'est pas détecté

- Vérifier que le Bluetooth est activé sur le PC
- Rapprocher l'Arduino du PC (portée BLE ~10m)
- Redémarrer l'Arduino
- Vérifier dans le moniteur série que le BLE est bien initialisé

### Erreur "Device not found"

- Attendre quelques secondes après le démarrage de l'Arduino
- Augmenter le timeout de scan dans le code Python (ligne 30)
- Vérifier le nom de l'appareil dans le code Arduino et Python

### Données erratiques

- Vérifier la qualité de la connexion Bluetooth
- Ajuster le délai dans la boucle Arduino (ligne 138)
- Réduire la fréquence d'envoi des données

### Windows: Bluetooth ne fonctionne pas

- Vérifier que le service Bluetooth est démarré
- Installer les pilotes Bluetooth à jour
- Certains adaptateurs Bluetooth nécessitent des permissions administrateur

## Structure du projet

```
.
├── arduino_ble_sensors.ino   # Code Arduino (capteurs → BLE)
├── pc_ble_receiver.py        # Script Python (BLE → affichage terminal)
├── pc_ble_visualizer.py      # Script Python (BLE → graphiques)
├── pc_ble_logger.py          # Script Python (BLE → CSV)
├── requirements.txt          # Dépendances Python
├── README_BLE.md             # Documentation complète (ce fichier)
├── GUIDE_PRES02.md           # Guide du capteur de force PRES02
└── QUICKSTART.md             # Guide de démarrage rapide
```

## Personnalisation

### Modifier la fréquence d'envoi

Dans `arduino_ble_sensors.ino`, ligne 138:
```cpp
delay(100);  // 100ms = 10 fois par seconde
```

### Changer le nom BLE

Dans `arduino_ble_sensors.ino`, ligne 77:
```cpp
BLE.setLocalName("Arduino_Sensors");  // Changer le nom ici
```

Et dans `pc_ble_receiver.py`, ligne 17:
```python
self.device_name = "Arduino_Sensors"  # Même nom
```

### Ajouter un filtre aux données

Vous pouvez ajouter un filtre passe-bas pour lisser les données dans le code Arduino:
```cpp
// Moyenne mobile simple
float filteredValue = (previousValue * 0.9) + (newValue * 0.1);
```

## Ressources supplémentaires

- Documentation Arduino BLE: https://www.arduino.cc/reference/en/libraries/arduinoble/
- Documentation Bleak (Python): https://bleak.readthedocs.io/
- Datasheet Arduino Nano 33 BLE Sense Rev2: https://docs.arduino.cc/hardware/nano-33-ble-sense-rev2

## Support

Pour des questions ou problèmes:
1. Vérifier les messages dans le moniteur série Arduino
2. Activer le mode verbose dans le script Python
3. Consulter la documentation officielle Arduino

## Licence

Code libre d'utilisation pour projets éducatifs et personnels.
