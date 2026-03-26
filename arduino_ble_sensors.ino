/*
 * Arduino Nano 33 BLE Sense Rev2 - Envoi de données capteurs via BLE
 * Capteurs: Lumière (APDS9960), Accéléromètre (BMI270), Son (MP34DT06JTR)
 * Capteur de poids: PRES02 2kg JOY-IT (FSR analogique)
 */

#include <ArduinoBLE.h>
#include <Arduino_BMI270_BMM150.h>  // Accéléromètre/Gyroscope
#include <Arduino_APDS9960.h>       // Capteur de lumière et proximité
#include <PDM.h>                    // Microphone

// Configuration du capteur de poids PRES02
#define FORCE_SENSOR_PIN A0         // Pin analogique pour le PRES02
#define MAX_FORCE_KG 2.0            // Capacité maximale du capteur (2kg)

// UUID personnalisés pour le service BLE
#define SERVICE_UUID        "19b10000-e8f2-537e-4f6c-d104768a1214"
#define ACCEL_CHAR_UUID     "19b10001-e8f2-537e-4f6c-d104768a1214"
#define LIGHT_CHAR_UUID     "19b10002-e8f2-537e-4f6c-d104768a1214"
#define SOUND_CHAR_UUID     "19b10003-e8f2-537e-4f6c-d104768a1214"
#define WEIGHT_CHAR_UUID    "19b10004-e8f2-537e-4f6c-d104768a1214"

// Service et caractéristiques BLE
BLEService sensorService(SERVICE_UUID);
BLECharacteristic accelCharacteristic(ACCEL_CHAR_UUID, BLERead | BLENotify, 12); // 3 floats (x,y,z)
BLECharacteristic lightCharacteristic(LIGHT_CHAR_UUID, BLERead | BLENotify, 4);  // 1 int
BLECharacteristic soundCharacteristic(SOUND_CHAR_UUID, BLERead | BLENotify, 4);  // 1 float
BLECharacteristic weightCharacteristic(WEIGHT_CHAR_UUID, BLERead | BLENotify, 4); // 1 float

// Variables pour le microphone
static const char channels = 1;
static const int frequency = 16000;
short sampleBuffer[512];
volatile int samplesRead;

// Variables pour les données des capteurs
float accelX, accelY, accelZ;
int lightLevel;
float soundLevel;
float forceKg = 0.0;

// Variables de calibration pour le PRES02
int forceZero = 0;              // Valeur à vide (sera calibré au démarrage)
int forceMax = 4095;            // Valeur ADC maximale (12 bits)
float calibrationFactor = 1.0;  // Facteur de correction

void setup() {
  Serial.begin(9600);
  while (!Serial);

  Serial.println("Initialisation des capteurs...");

  // Initialisation de l'IMU (accéléromètre)
  if (!IMU.begin()) {
    Serial.println("Échec de l'initialisation de l'IMU!");
    while (1);
  }
  Serial.println("IMU initialisé");

  // Initialisation du capteur de lumière
  if (!APDS.begin()) {
    Serial.println("Échec de l'initialisation APDS9960!");
    while (1);
  }
  Serial.println("Capteur de lumière initialisé");

  // Initialisation du microphone
  PDM.onReceive(onPDMdata);
  if (!PDM.begin(channels, frequency)) {
    Serial.println("Échec de l'initialisation du PDM!");
    while (1);
  }
  Serial.println("Microphone initialisé");

  // Initialisation du capteur de force PRES02
  pinMode(FORCE_SENSOR_PIN, INPUT);
  analogReadResolution(12);  // Résolution 12 bits (0-4095)

  // Calibration à vide
  Serial.println("Calibration du capteur de force...");
  Serial.println("Assurez-vous qu'aucune charge n'est appliquée");
  delay(2000);

  // Moyenne de 50 lectures pour calibration à vide
  long sum = 0;
  for (int i = 0; i < 50; i++) {
    sum += analogRead(FORCE_SENSOR_PIN);
    delay(20);
  }
  forceZero = sum / 50;

  Serial.print("Valeur à vide: ");
  Serial.println(forceZero);
  Serial.println("Capteur de force PRES02 initialisé");

  // Initialisation BLE
  if (!BLE.begin()) {
    Serial.println("Échec de l'initialisation BLE!");
    while (1);
  }

  // Configuration du service BLE
  BLE.setLocalName("Arduino_Sensors");
  BLE.setAdvertisedService(sensorService);

  sensorService.addCharacteristic(accelCharacteristic);
  sensorService.addCharacteristic(lightCharacteristic);
  sensorService.addCharacteristic(soundCharacteristic);
  sensorService.addCharacteristic(weightCharacteristic);

  BLE.addService(sensorService);

  // Valeurs initiales
  byte accelData[12] = {0};
  accelCharacteristic.writeValue(accelData, 12);

  int lightData = 0;
  lightCharacteristic.writeValue(lightData);

  float soundData = 0.0;
  soundCharacteristic.writeValue(soundData);

  float weightData = 0.0;
  weightCharacteristic.writeValue(weightData);

  // Commencer la diffusion
  BLE.advertise();
  Serial.println("BLE en attente de connexion...");
}

void loop() {
  // Attendre une connexion BLE
  BLEDevice central = BLE.central();

  if (central) {
    Serial.print("Connecté à: ");
    Serial.println(central.address());

    while (central.connected()) {
      // Lire l'accéléromètre
      if (IMU.accelerationAvailable()) {
        IMU.readAcceleration(accelX, accelY, accelZ);

        // Envoyer les données d'accélération
        byte accelData[12];
        memcpy(accelData, &accelX, 4);
        memcpy(accelData + 4, &accelY, 4);
        memcpy(accelData + 8, &accelZ, 4);
        accelCharacteristic.writeValue(accelData, 12);

        Serial.print("Accel: X=");
        Serial.print(accelX);
        Serial.print(" Y=");
        Serial.print(accelY);
        Serial.print(" Z=");
        Serial.println(accelZ);
      }

      // Lire le capteur de lumière
      if (APDS.colorAvailable()) {
        int r, g, b, a;
        APDS.readColor(r, g, b, a);
        lightLevel = a; // Intensité ambiante

        lightCharacteristic.writeValue(lightLevel);

        Serial.print("Lumière: ");
        Serial.println(lightLevel);
      }

      // Lire le niveau sonore
      if (samplesRead) {
        // Calculer le niveau sonore moyen (RMS)
        float sum = 0;
        for (int i = 0; i < samplesRead; i++) {
          sum += abs(sampleBuffer[i]);
        }
        soundLevel = sum / samplesRead;

        soundCharacteristic.writeValue(soundLevel);

        Serial.print("Son: ");
        Serial.println(soundLevel);

        samplesRead = 0;
      }

      // Lire le capteur de force PRES02
      int forceRaw = analogRead(FORCE_SENSOR_PIN);

      // Conversion en kg (0-2kg)
      if (forceRaw > forceZero) {
        // Valeur normalisée entre 0 et 1
        float normalized = (float)(forceRaw - forceZero) / (forceMax - forceZero);
        // Conversion en kg avec facteur de calibration
        forceKg = normalized * MAX_FORCE_KG * calibrationFactor;
        // Limiter aux valeurs positives
        forceKg = max(0.0f, forceKg);
      } else {
        forceKg = 0.0;
      }

      weightCharacteristic.writeValue(forceKg);

      Serial.print("Force: ");
      Serial.print(forceKg, 3);
      Serial.print(" kg (raw: ");
      Serial.print(forceRaw);
      Serial.println(")");

      delay(100); // Délai entre les lectures
    }

    Serial.print("Déconnecté de: ");
    Serial.println(central.address());
  }
}

// Callback pour le microphone PDM
void onPDMdata() {
  int bytesAvailable = PDM.available();
  PDM.read(sampleBuffer, bytesAvailable);
  samplesRead = bytesAvailable / 2;
}
