#include <Wire.h>
#include <LiquidCrystal_I2C.h>

// Alamat I2C biasanya 0x27, kalau layar kosong coba 0x3F
LiquidCrystal_I2C lcd(0x27, 16, 2);

const int sensorPin = A0;

// Isi setelah kalibrasi
const int nilaiKering = 900;  // sensor di udara terbuka
const int nilaiBasah  = 200;   // sensor dicelup air

int bacaRataRata(int pin, int jumlah = 10) {
  long total = 0;
  for (int i = 0; i < jumlah; i++) {
    total += analogRead(pin);
    delay(10);
  }
  return total / jumlah;
}

void setup() {
  Serial.begin(9600);
  pinMode(sensorPin, INPUT);

  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("Sensor Tanah");
  lcd.setCursor(0, 1);
  lcd.print("Memulai...");
  delay(1500);
  lcd.clear();
}

void loop() {
  int adc = bacaRataRata(sensorPin);
  int persen = map(adc, nilaiKering, nilaiBasah, 0, 100);
  persen = constrain(persen, 0, 100);

  String status;
  if (adc >= 1020) {
    status = "KABEL AO LEPAS";
  } else if (adc <= 5) {
    status = "KORSLET/SALAH";
  } else if (persen < 30) {
    status = "Kering";
  } else if (persen < 70) {
    status = "Lembap";
  } else {
    status = "Basah";
  }

  // Baris 1: ADC dan persen
  lcd.setCursor(0, 0);
  lcd.print("ADC:");
  lcd.print(adc);
  lcd.print(" ");
  lcd.print(persen);
  lcd.print("%    ");   // spasi untuk menghapus sisa karakter

  // Baris 2: status
  lcd.setCursor(0, 1);
  lcd.print(status);
  lcd.print("        "); // spasi untuk menghapus sisa karakter

  // Serial Monitor
  Serial.print("ADC: ");
  Serial.print(adc);
  Serial.print(" | ");
  Serial.print(persen);
  Serial.print("% | ");
  Serial.println(status);

  delay(5000);
}