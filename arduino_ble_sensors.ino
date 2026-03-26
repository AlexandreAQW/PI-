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

// ⚠️ CORRECTION ICI : On utilise les bons types de caractéristiques !
BLECharacteristic accelCharacteristic(ACCEL_CHAR_UUID, BLERead | BLENotify, 12); // Reste générique pour envoyer un tableau de bytes
BLEIntCharacteristic lightCharacteristic(LIGHT_CHAR_UUID, BLERead | BLENotify);  
BLEFloatCharacteristic soundCharacteristic(SOUND_CHAR_UUID, BLERead | BLENotify);  
BLEFloatCharacteristic weightCharacteristic(WEIGHT_CHAR_UUID, BLERead | BLENotify); 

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
  Serial.begin(115200); // Vitesse plus rapide, c'est mieux !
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

  // Valeurs initiales (CORRIGÉES POUR ÉVITER LES ERREURS)
  byte accelData[12] = {0};
  accelCharacteristic.writeValue(accelData, 12);
  
  lightCharacteristic.writeValue((int)0);
  soundCharacteristic.writeValue((float)0.0);
  weightCharacteristic.writeValue((float)0.0);

  // Commencer la diffusion
  BLE.advertise();
  Serial.println("BLE en attente de connexion...");
}

void loop() {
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
      }

      // Lire le capteur de lumière
      if (APDS.colorAvailable()) {
        int r, g, b, a;
        APDS.readColor(r, g, b, a);
        lightLevel = a; 
        lightCharacteristic.writeValue(lightLevel); // Plus d'erreur ici !
      }

      // Lire le niveau sonore
      if (samplesRead) {
        float sum = 0;
        for (int i = 0; i < samplesRead; i++) {
          sum += abs(sampleBuffer[i]);
        }
        soundLevel = sum / samplesRead;
        soundCharacteristic.writeValue(soundLevel); // Plus d'erreur ici !
        samplesRead = 0;
      }

      // Lire le capteur de force PRES02
      int forceRaw = analogRead(FORCE_SENSOR_PIN);

      if (forceRaw > forceZero) {
        float normalized = (float)(forceRaw - forceZero) / (forceMax - forceZero);
        forceKg = normalized * MAX_FORCE_KG * calibrationFactor;
        forceKg = max(0.0f, forceKg);
      } else {
        forceKg = 0.0;
      }

      weightCharacteristic.writeValue(forceKg); // Plus d'erreur ici !

      delay(100); 
    }

    Serial.print("Déconnecté de: ");
    Serial.println(central.address());
  }
}

void onPDMdata() {
  int bytesAvailable = PDM.available();
  PDM.read(sampleBuffer, bytesAvailable);
  samplesRead = bytesAvailable / 2;
}