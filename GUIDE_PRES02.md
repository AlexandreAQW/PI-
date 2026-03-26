# Guide d'installation - Capteur de force PRES02 JOY-IT (2kg)

## Description du capteur

Le **PRES02** de JOY-IT est un capteur de force de type FSR (Force Sensing Resistor) avec une capacité maximale de **2 kilogrammes**. Il fournit une sortie analogique proportionnelle à la force appliquée.

### Caractéristiques techniques

- **Modèle**: PRES02 (JOY-IT)
- **Type**: FSR (Force Sensing Resistor)
- **Plage de mesure**: 0 - 2 kg
- **Sortie**: Analogique (résistance variable)
- **Tension d'alimentation**: 3.3V - 5V
- **Interface**: 3 fils (VCC, GND, Signal)
- **Résolution**: Dépend de l'ADC (12 bits = 0-4095 sur Arduino Nano 33 BLE)
- **Temps de réponse**: < 3 ms

## Câblage sur Arduino Nano 33 BLE Sense Rev2

### Schéma de connexion

```
Capteur PRES02         Arduino Nano 33 BLE Sense Rev2
┌───────────┐
│  PRES02   │
│           │
│  [Rouge]  │──────────────────> 3.3V
│  [Noir]   │──────────────────> GND
│  [Jaune]  │──────────────────> A0 (ou autre pin analogique)
│           │
└───────────┘
```

### Branchement détaillé

| Fil du PRES02 | Couleur | Arduino Pin | Description |
|---------------|---------|-------------|-------------|
| VCC           | Rouge   | 3.3V        | Alimentation positive |
| GND           | Noir    | GND         | Masse |
| OUT           | Jaune   | A0          | Signal analogique |

**Important**: Utilisez **3.3V** plutôt que 5V pour éviter d'endommager le capteur ou l'Arduino.

## Configuration dans le code Arduino

Le code fourni (`arduino_ble_sensors.ino`) est déjà configuré pour le PRES02 :

```cpp
// Pin du capteur de force
#define FORCE_SENSOR_PIN A0

// Dans setup()
pinMode(FORCE_SENSOR_PIN, INPUT);
analogReadResolution(12);  // 12 bits = 0-4095

// Lecture du capteur
int forceRaw = analogRead(FORCE_SENSOR_PIN);
```

## Calibration

### Calibration automatique à vide

Le code effectue automatiquement une calibration à vide au démarrage :

1. Au démarrage, le capteur mesure la valeur de base (sans charge)
2. Cette valeur est stockée comme référence zéro
3. Toutes les mesures suivantes sont relatives à cette valeur

**Procédure**:
1. Ne mettez **aucune charge** sur le capteur
2. Téléversez le code
3. Attendez le message "Calibration du capteur de force..."
4. Le système calibre automatiquement en 2 secondes

### Calibration avec poids connu

Pour améliorer la précision, calibrez avec un poids connu :

1. **Téléverser le code initial** (déjà fait)

2. **Placer un poids connu** (ex: 1 kg)

3. **Noter la valeur affichée** dans le moniteur série:
   ```
   Force: 0.850 kg (raw: 2450)
   ```

4. **Calculer le facteur de correction**:
   ```
   Facteur = Poids_réel / Poids_mesuré
   Exemple: 1.000 / 0.850 = 1.176
   ```

5. **Modifier le code** ligne ~36:
   ```cpp
   float calibrationFactor = 1.176;  // Votre valeur calculée
   ```

6. **Retéléverser le code**

### Méthode de calibration avancée

Pour une meilleure précision, utilisez plusieurs points de calibration :

```cpp
// Ajouter au début du code
void calibrateWithKnownWeight() {
  Serial.println("\n=== CALIBRATION AVANCÉE ===");
  Serial.println("1. Retirez toute charge");
  Serial.println("2. Attendez la stabilisation...");
  delay(3000);

  // Mesure à vide
  long sumZero = 0;
  for (int i = 0; i < 100; i++) {
    sumZero += analogRead(FORCE_SENSOR_PIN);
    delay(10);
  }
  forceZero = sumZero / 100;
  Serial.print("Valeur à vide: ");
  Serial.println(forceZero);

  Serial.println("\n3. Placez un poids de 1kg");
  Serial.println("4. Appuyez sur entrée quand prêt...");
  while (!Serial.available());
  Serial.read();

  delay(2000);

  // Mesure avec poids connu
  long sumLoad = 0;
  for (int i = 0; i < 100; i++) {
    sumLoad += analogRead(FORCE_SENSOR_PIN);
    delay(10);
  }
  int forceAt1kg = sumLoad / 100;

  Serial.print("Valeur à 1kg: ");
  Serial.println(forceAt1kg);

  // Calculer le facteur de calibration
  float range = forceAt1kg - forceZero;
  calibrationFactor = (forceMax - forceZero) / (range * 2.0);  // *2.0 car 1kg = 50% de 2kg

  Serial.print("Facteur de calibration calculé: ");
  Serial.println(calibrationFactor, 4);
  Serial.println("Copiez cette valeur dans le code!");
}
```

Appelez cette fonction dans `setup()` si nécessaire.

## Lecture des valeurs

### Valeurs brutes (ADC)

- **Minimum** (à vide): ~100-500 (selon capteur)
- **Maximum** (2kg): ~3800-4095
- **Résolution**: 4096 niveaux (12 bits)

### Conversion en kilogrammes

Le code convertit automatiquement :

```cpp
// Normalisation 0-1
float normalized = (float)(forceRaw - forceZero) / (forceMax - forceZero);

// Conversion en kg
forceKg = normalized * MAX_FORCE_KG * calibrationFactor;
```

### Affichage dans le moniteur série

```
Force: 0.542 kg (raw: 2156)
Force: 1.234 kg (raw: 3421)
Force: 0.000 kg (raw: 105)
```

## Filtrage des données

### Problème: Bruit et instabilité

Les capteurs FSR peuvent être bruités. Voici plusieurs méthodes de filtrage :

### 1. Moyenne mobile simple

```cpp
#define FILTER_SAMPLES 10
float forceBuffer[FILTER_SAMPLES];
int filterIndex = 0;

float getFilteredForce(float newValue) {
  forceBuffer[filterIndex] = newValue;
  filterIndex = (filterIndex + 1) % FILTER_SAMPLES;

  float sum = 0;
  for (int i = 0; i < FILTER_SAMPLES; i++) {
    sum += forceBuffer[i];
  }

  return sum / FILTER_SAMPLES;
}

// Utilisation
forceKg = getFilteredForce(forceKg);
```

### 2. Filtre passe-bas (EMA - Exponential Moving Average)

```cpp
float filteredForce = 0.0;
float alpha = 0.2;  // 0-1, plus c'est petit plus c'est lissé

void loop() {
  // ... lecture du capteur ...

  // Appliquer le filtre
  filteredForce = alpha * forceKg + (1 - alpha) * filteredForce;

  // Utiliser filteredForce au lieu de forceKg
  weightCharacteristic.writeValue(filteredForce);
}
```

### 3. Filtre médian (robuste aux pics)

```cpp
#include <algorithm>

float getMedianForce() {
  const int samples = 9;
  float readings[samples];

  for (int i = 0; i < samples; i++) {
    int raw = analogRead(FORCE_SENSOR_PIN);
    float normalized = (float)(raw - forceZero) / (forceMax - forceZero);
    readings[i] = normalized * MAX_FORCE_KG * calibrationFactor;
    delay(5);
  }

  std::sort(readings, readings + samples);
  return readings[samples / 2];
}
```

### 4. Seuil de détection

Pour éliminer les petites valeurs parasites :

```cpp
#define FORCE_THRESHOLD 0.05  // kg

if (forceKg < FORCE_THRESHOLD) {
  forceKg = 0.0;
}
```

## Optimisation de la précision

### 1. Stabilité mécanique

- Placer le capteur sur une surface **plane et rigide**
- Éviter les vibrations
- Centrer la charge sur le capteur
- Utiliser un support anti-dérapant

### 2. Température

- Les FSR sont sensibles à la température
- Laisser le capteur se stabiliser quelques minutes
- Effectuer une nouvelle tare si la température change

### 3. Temps de stabilisation

Ajouter un délai avant la lecture :

```cpp
// Attendre que la force se stabilise
delay(50);
int forceRaw = analogRead(FORCE_SENSOR_PIN);
```

### 4. Multiple lectures

Faire plusieurs lectures et moyenner :

```cpp
int readForce() {
  long sum = 0;
  const int samples = 10;

  for (int i = 0; i < samples; i++) {
    sum += analogRead(FORCE_SENSOR_PIN);
    delay(5);
  }

  return sum / samples;
}
```

## Dépannage

### Problème: Valeurs à zéro

**Causes possibles**:
- Mauvais branchement
- Pin analogique incorrect
- Capteur défectueux

**Solutions**:
1. Vérifier les connexions (VCC, GND, Signal)
2. Tester avec un autre pin analogique (A1, A2, etc.)
3. Vérifier la tension d'alimentation (3.3V)
4. Tester le capteur avec un multimètre (résistance variable)

### Problème: Valeurs instables

**Solutions**:
1. Appliquer un filtre (voir section filtrage)
2. Stabiliser mécaniquement le capteur
3. Éloigner des sources d'interférences (moteurs, WiFi)
4. Ajouter un condensateur 100nF entre VCC et GND

### Problème: Valeurs bloquées au maximum

**Causes**:
- Court-circuit ou mauvaise connexion
- Pin mal configuré

**Solutions**:
1. Vérifier qu'aucun fil ne touche un autre
2. Vérifier `analogReadResolution(12)`
3. Tester avec le moniteur série et `Serial.println(analogRead(A0))`

### Problème: Dérive dans le temps

**Solutions**:
1. Effectuer une tare périodique:
   ```cpp
   if (forceKg < 0.01) {  // Si aucune charge détectée
     forceZero = analogRead(FORCE_SENSOR_PIN);
   }
   ```
2. Laisser le capteur se réchauffer 5 minutes avant utilisation

### Problème: Précision insuffisante

**Solutions**:
1. Calibrer avec plusieurs poids connus
2. Utiliser une courbe de calibration non-linéaire
3. Augmenter le nombre de lectures moyennées
4. Améliorer la stabilité mécanique

## Résolution et plage

### Résolution théorique

- **ADC 12 bits**: 4096 niveaux
- **Plage**: 2 kg
- **Résolution**: 2000g / 4096 ≈ **0.49 grammes**

### Précision pratique

En réalité, la précision dépend de :
- Qualité du capteur: ±2-5% typique
- Calibration: ±1-3%
- Bruit électrique: ±0.5%
- Stabilité mécanique: variable

**Précision attendue**: ±10-50 grammes selon les conditions

## Exemple d'utilisation

### Détection de présence

```cpp
#define PRESENCE_THRESHOLD 0.1  // 100g

if (forceKg > PRESENCE_THRESHOLD) {
  Serial.println("Objet détecté!");
} else {
  Serial.println("Pas d'objet");
}
```

### Détection de surcharge

```cpp
if (forceKg > MAX_FORCE_KG * 0.9) {  // 90% de la capacité
  Serial.println("ATTENTION: Surcharge!");
  // Envoyer une alerte via BLE
}
```

### Mesure de poids en continu

```cpp
void printWeight() {
  Serial.print("Poids: ");

  if (forceKg < 1.0) {
    Serial.print(forceKg * 1000, 0);  // Afficher en grammes
    Serial.println(" g");
  } else {
    Serial.print(forceKg, 2);  // Afficher en kg
    Serial.println(" kg");
  }
}
```

## Caractéristiques du PRES02

### Avantages

✅ Simple à utiliser (sortie analogique)
✅ Pas de bibliothèque requise
✅ Faible coût
✅ Compact
✅ Temps de réponse rapide
✅ Fonctionne en 3.3V

### Limitations

❌ Précision limitée (±2-5%)
❌ Sensible à la température
❌ Dérive dans le temps
❌ Non linéaire sur toute la plage
❌ Sensible au point d'application de la force

### Comparaison avec HX711 + Load Cell

| Caractéristique | PRES02 FSR | HX711 + Load Cell |
|-----------------|------------|-------------------|
| Précision | ±2-5% | ±0.05-0.1% |
| Coût | € | €€ |
| Installation | Simple | Complexe |
| Calibration | Basique | Avancée |
| Dérive | Moyenne | Faible |
| Répétabilité | Bonne | Excellente |

## Ressources

### Documentation officielle

- [JOY-IT PRES02 Datasheet](https://joy-it.net/en/products/SEN-PRES02)
- [Arduino analogRead()](https://www.arduino.cc/reference/en/language/functions/analog-io/analogread/)

### Code exemple complet

Le code complet est disponible dans `arduino_ble_sensors.ino`

### Support

Pour des questions spécifiques au PRES02 :
- Documentation JOY-IT
- Forums Arduino
- GitHub du projet

## Conclusion

Le capteur PRES02 est une solution simple et économique pour mesurer des forces jusqu'à 2kg. Bien que moins précis qu'une cellule de charge professionnelle, il est parfaitement adapté pour :
- Détection de présence
- Mesures approximatives
- Prototypage rapide
- Applications éducatives

Pour obtenir les meilleures performances, pensez à :
1. Calibrer avec un poids connu
2. Appliquer un filtrage logiciel
3. Stabiliser mécaniquement le montage
4. Effectuer une tare régulière
