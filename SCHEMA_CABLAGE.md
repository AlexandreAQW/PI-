# Schéma de câblage complet

## Vue d'ensemble

```
                    ┌────────────────────────────────────┐
                    │  Arduino Nano 33 BLE Sense Rev2   │
                    │                                    │
                    │  Capteurs intégrés:                │
                    │  - BMI270 (Accéléromètre)         │
                    │  - APDS9960 (Lumière)             │
                    │  - MP34DT06JTR (Microphone)       │
                    │                                    │
                    │         Pins utilisés:             │
 ┌─────────────────>│  A0  ← Signal PRES02              │
 │                  │  3.3V → Alimentation              │<──────┐
 │                  │  GND  → Masse                     │<────┐ │
 │                  │                                    │     │ │
 │                  │  USB ← Programmation/Alim         │     │ │
 │                  └────────────────────────────────────┘     │ │
 │                              ↓ Bluetooth Low Energy         │ │
 │                              ↓                               │ │
 │                       ┌────────────┐                        │ │
 │                       │     PC     │                        │ │
 │                       │  (Windows) │                        │ │
 │                       │            │                        │ │
 │                       │  Python    │                        │ │
 │                       │  Bleak lib │                        │ │
 │                       └────────────┘                        │ │
 │                                                              │ │
 │   ┌──────────────────────────────────────────────────────┐  │ │
 │   │         Capteur PRES02 2kg (JOY-IT)                 │  │ │
 │   │         Force Sensing Resistor (FSR)                │  │ │
 │   │                                                      │  │ │
 │   │         Fils:                                        │  │ │
 └───┤  Jaune  → Signal (sortie analogique)                │  │ │
     │  Rouge  → VCC (3.3V) ────────────────────────────────┼──┘ │
     │  Noir   → GND (masse) ───────────────────────────────┼────┘
     │                                                      │
     └──────────────────────────────────────────────────────┘
```

## Détail du câblage PRES02

```
PRES02                              Arduino Nano 33 BLE
┌─────────────┐
│   CAPTEUR   │
│   PRES02    │
│    2 kg     │
│             │
│ ┌─────────┐ │
│ │ Surface │ │  ← Appliquer la force ici (max 2kg)
│ │  active │ │
│ └─────────┘ │
│             │
│  [🔴 Rouge] ├──────────────────────→ 3.3V
│             │
│  [⚫ Noir]  ├──────────────────────→ GND
│             │
│  [🟡 Jaune] ├──────────────────────→ A0 (analogique)
│             │
└─────────────┘
```

## Pins utilisés

| Fonction | Pin | Type | Connecté à |
|----------|-----|------|------------|
| Force analogique | A0 | Entrée | Signal PRES02 (jaune) |
| Alimentation | 3.3V | Sortie | VCC PRES02 (rouge) |
| Masse | GND | - | GND PRES02 (noir) |
| Programmation | USB | - | PC (câble USB) |
| Communication | BLE | Radio | PC Bluetooth |

## Pins disponibles (non utilisés)

Si vous voulez ajouter d'autres capteurs:
- **Analogiques**: A1, A2, A3, A4, A5, A6, A7
- **Digitaux**: D2-D13
- **I2C**: SDA (A4), SCL (A5)
- **SPI**: MISO, MOSI, SCK, SS

## Flux de données

```
PRES02 (Force) ───> A0 (ADC 12-bit) ───> Arduino
                     ↓                      ↓
                 0-4095 digital      Conversion en kg
                                           ↓
APDS9960 (Lumière) ───────────────> Arduino ←── IMU (Accel)
                                           ↓
MP34DT06JTR (Son) ─────────────────> Arduino
                                           ↓
                                    Service BLE
                                           ↓
                                  UUID Caractéristiques
                                  - 0x1001 Accel (12 bytes)
                                  - 0x1002 Light (4 bytes)
                                  - 0x1003 Sound (4 bytes)
                                  - 0x1004 Force (4 bytes)
                                           ↓
                                    Bluetooth LE
                                           ↓
                                          PC
                                           ↓
                              ┌────────────┼────────────┐
                              ↓            ↓            ↓
                       Terminal      Graphiques       CSV
                  (receiver.py)   (visualizer.py) (logger.py)
```

## Configuration ADC pour PRES02

```
Résolution: 12 bits
Plage ADC: 0 - 4095
Référence: 3.3V

Capteur PRES02:
Plage physique: 0 - 2 kg
Type: FSR (résistance variable)

Conversion:
┌──────────────────────────────────────┐
│ Valeur brute (raw)                   │
│        ↓                              │
│ Normalisation (0-1)                  │
│ = (raw - zero) / (max - zero)        │
│        ↓                              │
│ Conversion en kg                     │
│ = normalized × 2.0 × calibration     │
│        ↓                              │
│ Force en kg (0.000 - 2.000)          │
└──────────────────────────────────────┘
```

## Calibration au démarrage

```
Séquence au power-on:

1. wait 2 secondes
2. Lecture de 50 échantillons à vide
3. Calcul de la moyenne → forceZero
4. Stockage comme référence
5. Prêt pour mesures

Toutes les mesures suivantes:
force_corrigée = analogRead(A0) - forceZero
```

## Considérations électriques

### PRES02
- **Tension d'alimentation**: 3.3V (recommandé) ou 5V
- **Courant**: < 5 mA
- **Résistance**: Variable de ~10kΩ à ~200Ω selon la force
- **Temps de réponse**: < 3 ms

### Arduino Nano 33 BLE
- **Alimentation**: USB 5V ou VIN 5-21V
- **Sortie 3.3V**: Max 50 mA (suffisant pour PRES02)
- **ADC**: 12 bits, référence 3.3V
- **BLE**: Nordic nRF52840, Bluetooth 5.0

## Considérations mécaniques

### Montage du PRES02

```
Vue de côté du capteur:

Mauvais ❌:
    Force latérale ←
         ╱
    ┌───╱─┐
    │  ╱  │  ← Capteur
    └─────┘
    Support

Bon ✓:
      ↓ Force verticale
      ↓
    ┌─────┐
    │     │  ← Capteur
    └─────┘
    Support stable
```

**Recommandations**:
- Surface plane et rigide
- Force perpendiculaire au capteur
- Centrer la charge
- Éviter les vibrations
- Ne pas dépasser 2 kg!

## Distance Bluetooth

```
Arduino                              PC

  [BLE]  <------ 0 à 10 mètres -----> [BLE]

  Portée optimale: 1-5 mètres
  Obstacles à éviter: murs épais, métal, eau
```

## Alimentation

### Options d'alimentation pour l'Arduino

1. **USB** (recommandé pour développement)
   ```
   PC USB ────> Arduino USB ─────> Capteurs alimentés
   ```

2. **Batterie externe**
   ```
   Batterie ─> USB ─> Arduino ─> Capteurs
   (Power bank)
   ```

3. **Alimentation externe** (7-12V sur VIN)
   ```
   Adaptateur ─> VIN ─> Régulateur ─> 3.3V ─> Capteurs
   ```

**Note**: Pour une utilisation portable sans PC, utilisez une batterie USB et les données seront quand même envoyées via BLE vers le PC à proximité.

## Consommation électrique

| Composant | Courant | Notes |
|-----------|---------|-------|
| Arduino (idle) | ~15 mA | Sans transmission BLE |
| Arduino (BLE actif) | ~25 mA | Lors de transmission |
| PRES02 | < 5 mA | Constant |
| **Total** | ~30 mA | Autonomie ~10h avec 300mAh |

## Résumé du câblage (3 fils seulement!)

```
1. Rouge du PRES02 → 3.3V de l'Arduino
2. Noir du PRES02  → GND de l'Arduino
3. Jaune du PRES02 → A0 de l'Arduino

C'est tout! 🎉
```

## Checklist de connexion

- [ ] PRES02 connecté (3 fils)
- [ ] Arduino programmé avec le firmware BLE
- [ ] PC avec Bluetooth activé
- [ ] Python 3.8+ installé
- [ ] Bibliothèque bleak installée (`pip install bleak`)
- [ ] Aucune charge sur PRES02 au démarrage (calibration)
- [ ] Moniteur série ouvert (9600 baud) pour debug
- [ ] Arduino à moins de 5m du PC

Une fois tout OK → lancer `python pc_ble_receiver.py` ! 🚀
