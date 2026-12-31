// v2 mic cable / seating check (no meter needed).
//
// Holds the mic clock (pin 21) at a steady LOW, then HIGH, and reads both mic data pins
// (8 = DATA1, 6 = DATA2) with the Teensy's weak pull-down, then pull-up. With no clock
// running the mics sleep and release their data lines, so on correct wiring each data pin
// simply follows the pull. A reversed 6-pin cable instead ties DATA1 to the mic board's
// ground (which then sits on the clock line) and DATA2 to the mic board's supply.
//
// The test takes a few milliseconds once, after the USB serial port opens. Afterwards every
// pin used here is a plain input again and the results are reprinted every 2 s.
// DAC pins 2/3/4 are held LOW the whole time, so the DAC gets no clock and stays silent.

#include <Arduino.h>

static const uint8_t PIN_CLK = 21;
static const uint8_t PIN_D1 = 8;
static const uint8_t PIN_D2 = 6;
static const uint8_t DAC_PINS[] = {2, 3, 4};

// r[clk][pull][line]: clk 0 = LOW, 1 = HIGH; pull 0 = down, 1 = up; line 0 = DATA1, 1 = DATA2
static uint8_t r[2][2][2];

static void measure() {
  pinMode(PIN_CLK, OUTPUT);
  for (int clk = 0; clk < 2; clk++) {
    digitalWrite(PIN_CLK, clk ? HIGH : LOW);
    for (int pull = 0; pull < 2; pull++) {
      uint8_t mode = pull ? INPUT_PULLUP : INPUT_PULLDOWN;
      pinMode(PIN_D1, mode);
      pinMode(PIN_D2, mode);
      delay(5);
      r[clk][pull][0] = digitalRead(PIN_D1);
      r[clk][pull][1] = digitalRead(PIN_D2);
    }
  }
  digitalWrite(PIN_CLK, LOW);
  pinMode(PIN_CLK, INPUT);
  pinMode(PIN_D1, INPUT);
  pinMode(PIN_D2, INPUT);
}

static const char *verdict(int line) {
  bool follows_pull = true, follows_clk = true, always_high = true, always_low = true;
  for (int clk = 0; clk < 2; clk++) {
    for (int pull = 0; pull < 2; pull++) {
      uint8_t v = r[clk][pull][line];
      if (v != pull) follows_pull = false;
      if (v != clk) follows_clk = false;
      if (!v) always_high = false;
      if (v) always_low = false;
    }
  }
  if (follows_pull) return "FLOATING (follows the pull): not reversed; nothing drives it";
  if (follows_clk) return "FOLLOWS THE CLOCK PIN: tied to the clock net (reversed cable?)";
  if (always_high) return "HELD HIGH: tied to a supply (reversed cable puts mic VDD here)";
  if (always_low) return "HELD LOW: tied to ground";
  return "MIXED: unclear";
}

void setup() {
  for (uint8_t p : DAC_PINS) {
    pinMode(p, OUTPUT);
    digitalWrite(p, LOW);
  }
  pinMode(PIN_CLK, INPUT);
  pinMode(PIN_D1, INPUT);
  pinMode(PIN_D2, INPUT);
  while (!Serial && millis() < 15000) {
  }
  measure();
}

void loop() {
  Serial.println("MICWIRE clk pull  DATA1 DATA2");
  for (int clk = 0; clk < 2; clk++) {
    for (int pull = 0; pull < 2; pull++) {
      Serial.printf("MICWIRE %s  %s  %d     %d\n", clk ? "HIGH" : "LOW ", pull ? "up  " : "down",
                    r[clk][pull][0], r[clk][pull][1]);
    }
  }
  Serial.printf("MICWIRE DATA1 (pin 8): %s\n", verdict(0));
  Serial.printf("MICWIRE DATA2 (pin 6): %s\n", verdict(1));
  Serial.println("MICWIRE end");
  delay(2000);
}
