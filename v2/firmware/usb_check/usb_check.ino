// Bare Teensy 4.0 USB test. Does not test or protect the carrier's power rails.
#if !defined(ARDUINO_TEENSY40) || !defined(USB_SERIAL)
#error "Select Teensy 4.0 with USB Type Serial"
#endif

void setup() {
  // Audio outputs, mic clock and both mic data lines. No pulls or audio clocks.
  const uint8_t lines[] = {2, 3, 4, 21, 8, 6};
  for (uint8_t pin : lines) pinMode(pin, INPUT);
  Serial.begin(115200);
}

void loop() {
  static uint32_t last = 0;
  uint32_t now = millis();
  if (now - last >= 500) {
    last = now;
    if (Serial && Serial.availableForWrite() >= 32) {
      Serial.print("SONAR_USB_40 ");
      Serial.println(now);
    }
  }
}
