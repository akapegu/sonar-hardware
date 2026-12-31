// v2 speaker check: short audible beeps, one channel at a time, low level.
//
// DAC (PCM5102A) on I2S2: pin 2 = DIN, pin 3 = LRCK, pin 4 = BCK, 44.1 kHz from the Teensy Audio
// library (BCK = 64 fs, which the PCM5102A's internal PLL accepts with SCK grounded).
// Silent at start-up. Nothing plays until the computer sends a command, and never in the first
// 1.5 s after power-up (the bridge midpoint settles then).
//
// Command over USB serial: "B<ch><lvl>\n", ch = 1 (DAC left) or 2 (DAC right),
// lvl = 0..4 -> 3%, 6%, 12%, 25%, 35% of full scale. One 0.8 s beep at 3 kHz, then silence.
// The level is capped at 35% of full scale (the README's limit for chirps is 70%).
// Mic pins (21, 8, 6) are left as plain inputs: no mic clock.

#include <Audio.h>

AudioSynthWaveformSine sineL;
AudioSynthWaveformSine sineR;
AudioOutputI2S2 dac;
AudioConnection patchL(sineL, 0, dac, 0);
AudioConnection patchR(sineR, 0, dac, 1);

static const float LEVELS[] = {0.03f, 0.06f, 0.12f, 0.25f, 0.35f};
static const float MAX_LEVEL = 0.35f;
static const uint32_t BEEP_MS = 800;
static const uint32_t SETTLE_MS = 1500;

static void silence() {
  sineL.amplitude(0.0f);
  sineR.amplitude(0.0f);
}

void setup() {
  pinMode(21, INPUT);
  pinMode(8, INPUT);
  pinMode(6, INPUT);
  AudioMemory(8);
  sineL.frequency(3000);
  sineR.frequency(3000);
  silence();
  Serial.begin(115200);
}

void loop() {
  static char buf[8];
  static uint8_t n = 0;
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      buf[n] = 0;
      if (n == 3 && buf[0] == 'B' && (buf[1] == '1' || buf[1] == '2') && buf[2] >= '0' && buf[2] <= '4') {
        if (millis() < SETTLE_MS) {
          Serial.println("BEEP refused: still settling");
        } else {
          float a = LEVELS[buf[2] - '0'];
          if (a > MAX_LEVEL) a = MAX_LEVEL;
          if (buf[1] == '1') sineL.amplitude(a); else sineR.amplitude(a);
          Serial.printf("BEEP ch%c level %.0f%%\n", buf[1], a * 100);
          delay(BEEP_MS);
          silence();
          Serial.println("BEEP done");
        }
      } else if (n > 0) {
        Serial.println("BEEP unknown command");
      }
      n = 0;
    } else if (n < sizeof(buf) - 1) {
      buf[n++] = c;
    }
  }
}
