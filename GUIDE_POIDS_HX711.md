# Guide de câblage - Capteur de poids HX711

## Matériel nécessaire

1. **Module HX711** - Convertisseur analogique/numérique 24 bits pour cellule de charge
2. **Cellule de charge (Load Cell)** - Capteur de poids (5kg, 10kg, 20kg selon vos besoins)
3. **Câbles de connexion**

## Types de cellules de charge

### Cellule de charge à 4 fils (plus courante)
- **Rouge** (E+/VCC) - Alimentation positive
- **Noir** (E-/GND) - Masse alimentation
- **Blanc** (A-/S-) - Signal négatif
- **Vert** (A+/S+) - Signal positif

### Cellule de charge à 5 fils
- **Rouge** - E+ (Alimentation +)
- **Noir** - E- (Masse)
- **Blanc** - A- (Signal -)
- **Vert** - A+ (Signal +)
- **Jaune** - Shield/Blindage (ne pas connecter ou à la masse)

## Schéma de câblage

```
Cellule de charge          HX711                Arduino Nano 33 BLE
(Load Cell)               Module                Sense Rev2

  Rouge (E+) -----------> E+ / VCC
  Noir  (E-) -----------> E- / GND
  Vert  (A+) -----------> A+ / IN+
  Blanc (A-) -----------> A- / IN-

                          VCC -----------------> 3.3V ou 5V *
                          GND -----------------> GND
                          DT  -----------------> D2 (configurable)
                          SCK -----------------> D3 (configurable)

* Note: Vérifier la tension supportée par votre module HX711
  Certains modules acceptent 3.3V-5V, d'autres uniquement 5V
```

## Code Arduino - Configuration HX711

### Installation de la bibliothèque

1. Dans Arduino IDE: `Outils > Gérer les bibliothèques`
2. Rechercher: **HX711 Arduino Library** par Bogdan Necula
3. Cliquer sur "Installer"

### Code complet avec HX711

```cpp
#include <ArduinoBLE.h>
#include <Arduino_BMI270_BMM150.h>
#include <Arduino_APDS9960.h>
#include <PDM.h>
#include <HX711.h>  // Bibliothèque pour le capteur de poids

// Pins pour le HX711
#define LOADCELL_DOUT_PIN  2  // Data pin
#define LOADCELL_SCK_PIN   3  // Clock pin

HX711 scale;

// UUID BLE (identiques au code fourni)
#define SERVICE_UUID        "19b10000-e8f2-537e-4f6c-d104768a1214"
#define WEIGHT_CHAR_UUID    "19b10004-e8f2-537e-4f6c-d104768a1214"

// Variables
float weight = 0.0;
float calibration_factor = 2280.0;  // À ajuster selon votre cellule

void setup() {
  Serial.begin(9600);
  while (!Serial);

  // ... (autres initialisations) ...

  // Initialisation du HX711
  Serial.println("Initialisation du capteur de poids...");
  scale.begin(LOADCELL_DOUT_PIN, LOADCELL_SCK_PIN);

  // Configuration
  scale.set_scale(calibration_factor);
  scale.tare();  // Remise à zéro (retirer tout poids de la balance)

  Serial.println("Capteur de poids prêt");
  Serial.println("Placez un poids connu pour calibrer");
}

void loop() {
  BLEDevice central = BLE.central();

  if (central && central.connected()) {
    // Lecture du poids
    if (scale.is_ready()) {
      weight = scale.get_units(10);  // Moyenne de 10 lectures

      // Envoyer via BLE
      weightCharacteristic.writeValue(weight);

      Serial.print("Poids: ");
      Serial.print(weight, 2);
      Serial.println(" kg");
    } else {
      Serial.println("HX711 non prêt");
    }

    delay(100);
  }
}
```

## Calibration du capteur de poids

### Méthode 1: Calibration automatique

```cpp
void calibrate() {
  Serial.println("\n=== CALIBRATION ===");
  Serial.println("Retirez tout poids de la balance");
  Serial.println("Appuyez sur une touche...");
  while (!Serial.available());
  Serial.read();

  scale.set_scale();
  scale.tare();  // Remise à zéro

  Serial.println("Placez un poids connu (ex: 1kg)");
  Serial.println("Entrez le poids en grammes (ex: 1000):");
  while (!Serial.available());

  float known_weight = Serial.parseFloat();

  Serial.println("Lecture en cours...");
  delay(2000);

  long reading = scale.get_units(10);
  float calibration_factor = reading / known_weight;

  Serial.print("Facteur de calibration: ");
  Serial.println(calibration_factor);

  scale.set_scale(calibration_factor);
}
```

### Méthode 2: Test manuel

1. Téléverser le code avec `calibration_factor = 1.0`
2. Placer un poids connu (ex: 1kg = 1000g)
3. Noter la valeur affichée (ex: 456789)
4. Calculer: `nouveau_facteur = valeur_lue / poids_réel`
5. Exemple: `456789 / 1000 = 456.789`
6. Mettre à jour dans le code: `calibration_factor = 456.789`

## Dépannage

### Problème: Lectures instables ou erratiques

**Solutions:**
1. Vérifier les connexions (soudures si nécessaire)
2. Éloigner les câbles des sources d'interférences (moteurs, WiFi)
3. Utiliser des câbles blindés pour la cellule de charge
4. Ajouter un condensateur 100nF entre VCC et GND du HX711
5. Stabiliser mécaniquement la cellule de charge

### Problème: HX711 non détecté (is_ready() = false)

**Solutions:**
1. Vérifier l'alimentation (3.3V ou 5V selon le module)
2. Vérifier les pins DT et SCK
3. Inverser DT et SCK si nécessaire
4. Tester avec un autre module HX711

### Problème: Valeurs négatives ou inversées

**Solutions:**
1. Inverser les câbles A+ et A- sur le HX711
2. Ou multiplier la lecture par -1 dans le code:
   ```cpp
   weight = -scale.get_units(10);
   ```

### Problème: Dérive (drift) des mesures

**Solutions:**
1. Attendre que le capteur se stabilise (température)
2. Effectuer la tare régulièrement: `scale.tare()`
3. Utiliser un filtre passe-bas:
   ```cpp
   float filtered_weight = 0.9 * filtered_weight + 0.1 * weight;
   ```

## Amélioration: Filtrage avancé

### Filtre moyenne mobile

```cpp
#define SAMPLES 10
float weight_buffer[SAMPLES];
int buffer_index = 0;

float get_filtered_weight() {
  weight_buffer[buffer_index] = scale.get_units(1);
  buffer_index = (buffer_index + 1) % SAMPLES;

  float sum = 0;
  for (int i = 0; i < SAMPLES; i++) {
    sum += weight_buffer[i];
  }

  return sum / SAMPLES;
}
```

### Filtre médian (plus robuste aux outliers)

```cpp
#include <algorithm>

float get_median_weight() {
  const int samples = 9;
  float readings[samples];

  for (int i = 0; i < samples; i++) {
    readings[i] = scale.get_units(1);
    delay(10);
  }

  std::sort(readings, readings + samples);
  return readings[samples / 2];
}
```

## Montage mécanique

### Installation de la cellule de charge

1. **Type barre (beam load cell)**
   - Fixer une extrémité solidement
   - Appliquer le poids sur l'autre extrémité
   - Respecter la capacité maximale (ne pas dépasser!)

2. **Type S ou Type Z**
   - Fixer en position verticale
   - Poids suspendu ou posé selon le type

3. **Type bouton (button load cell)**
   - Utiliser 3 ou 4 cellules pour créer une balance plate
   - Nécessite un combinateur de signaux

### Conseils
- Surface stable et plane
- Protection contre les vibrations
- Éviter les contraintes latérales
- Ne jamais dépasser la capacité nominale

## Résolution et précision

- **HX711**: Résolution 24 bits
- **Précision typique**: ±0.05% de la capacité
- **Exemple avec cellule 5kg**:
  - Résolution: ~0.3g
  - Précision: ±2.5g

## Resources utiles

- Datasheet HX711: https://cdn.sparkfun.com/datasheets/Sensors/ForceFlex/hx711_english.pdf
- Bibliothèque Arduino: https://github.com/bogde/HX711
- Tutoriel SparkFun: https://learn.sparkfun.com/tutorials/load-cell-amplifier-hx711-breakout-hookup-guide

## Questions fréquentes

**Q: Quelle capacité de cellule choisir?**
R: Choisir une capacité 2x supérieure au poids maximum prévu pour une meilleure précision.

**Q: Puis-je utiliser plusieurs cellules?**
R: Oui, avec un combinateur (Wheatstone bridge) ou un module HX711 par cellule.

**Q: Le capteur dérive avec la température?**
R: Oui, les cellules de charge sont sensibles à la température. Utiliser une tare automatique ou une compensation thermique.

**Q: Quelle est la vitesse de lecture maximale?**
R: Le HX711 peut lire à 10Hz ou 80Hz selon la configuration. Compromis vitesse/précision.
