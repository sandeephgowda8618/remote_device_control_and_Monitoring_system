#include "config.h"

void setup() {
  Serial.begin(9600);
}

void loop() {
  int reading = analogRead(TEMP_SENSOR_PIN);
  Serial.println(reading);
  delay(1000);
}
