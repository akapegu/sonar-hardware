// v2 speaker test at the design rate: PCM5102A at 192 kHz, 22-55 kHz chirp (README section 7).
//
// Clocks (README section 7): audio PLL (PLL4) = 24 MHz x 51.2 = 1228.8 MHz.
//   SAI2 root = 1228.8 / 25 = 49.152 MHz; bit clock DIV 1 (/4) = 12.288 MHz = 64 x 192 kHz.
//   Pins: 2 = SAI2_TX_DATA (DAC DIN), 3 = SAI2_TX_SYNC (LRCK), 4 = SAI2_TX_BCLK (BCK).
//   Standard I2S, 2 x 32-bit words per frame; the DAC's own PLL locks to BCK (SCK grounded).
// The mic pins (21, 8, 6) are left as plain inputs: no mic clock in this sketch.
//
// Commands over USB serial, one per line, "<mode><ch><lvl>":
//   mode T = 3 kHz tone, 0.8 s        (audible: proves the DAC runs at 192 kHz)
//   mode S = sweep 3 -> 20 kHz, 2 s   (audible: pitch rises, then fades at your hearing limit)
//   mode C = 22-55 kHz chirps, 5 ms each, back to back, 2 s (inaudible)
//   ch  = 1 (DAC left) or 2 (DAC right)
//   lvl = 0..4 -> 3%, 6%, 12%, 25%, 35% of full scale
// Example: "T13" = tone on channel 1 at 25%.
//
// SAFETY:
//   * Silent after every reset or upload. Nothing plays in the first 1.5 s (bridge midpoint
//     settling, README section 9) or without a command.
//   * Hard cap 35% of full scale (compile-time, every sample clamped); the design limit for
//     chirps is 70%. Each sound fades in over 50 ms and out over 20 ms, then stops by itself.
//   * One channel at a time. Keep the speaker board off-head on the table.

#include <Arduino.h>

static constexpr float FS = 192000.0f;
static constexpr float LEVEL_CAP = 0.35f;
static_assert(LEVEL_CAP <= 0.70f, "README section 7: chirp amplitude at or below 0.7 FS");
static const float LEVELS[] = {0.03f, 0.06f, 0.12f, 0.25f, 0.35f};
static constexpr int32_t SAMPLE_LIMIT = (int32_t)(LEVEL_CAP * 2147483647.0f);
static constexpr uint32_t SETTLE_MS = 1500;

// Chirp: 22 -> 55 kHz linear, 5 ms = 960 samples, 0.2 ms raised-cosine edges.
static constexpr uint32_t CHIRP_N = 960;
static constexpr uint32_t TAPER_N = 38;
static float chirp[CHIRP_N];

enum Mode : uint8_t { M_OFF = 0, M_TONE, M_SWEEP, M_CHIRP };
static volatile uint8_t mode = M_OFF;
static volatile uint8_t channel = 1;
static volatile float target = 0.0f;       // requested level
static volatile uint32_t remaining = 0;    // samples left in this sound
static float level = 0.0f;                 // current (ramped) level, ISR only
static double phase = 0.0;                 // tone / sweep phase, cycles
static uint32_t elapsed = 0;               // samples since the sound started
static uint32_t chirp_pos = 0;
static volatile uint32_t tx_underruns = 0;

static void set_audio_pll(int nfact, int32_t nmult, uint32_t ndiv) {
  CCM_ANALOG_PLL_AUDIO = CCM_ANALOG_PLL_AUDIO_BYPASS | CCM_ANALOG_PLL_AUDIO_ENABLE |
                         CCM_ANALOG_PLL_AUDIO_POST_DIV_SELECT(2) |
                         CCM_ANALOG_PLL_AUDIO_DIV_SELECT(nfact);
  CCM_ANALOG_PLL_AUDIO_NUM = nmult & CCM_ANALOG_PLL_AUDIO_NUM_MASK;
  CCM_ANALOG_PLL_AUDIO_DENOM = ndiv & CCM_ANALOG_PLL_AUDIO_DENOM_MASK;
  CCM_ANALOG_PLL_AUDIO &= ~CCM_ANALOG_PLL_AUDIO_POWERDOWN;
  while (!(CCM_ANALOG_PLL_AUDIO & CCM_ANALOG_PLL_AUDIO_LOCK)) {
  }
  CCM_ANALOG_MISC2 &= ~(CCM_ANALOG_MISC2_DIV_MSB | CCM_ANALOG_MISC2_DIV_LSB);
  CCM_ANALOG_PLL_AUDIO &= ~CCM_ANALOG_PLL_AUDIO_BYPASS;
}

static inline int32_t clamp_sample(float v) {
  float s = v * 2147483647.0f;
  if (s > (float)SAMPLE_LIMIT) s = (float)SAMPLE_LIMIT;
  if (s < -(float)SAMPLE_LIMIT) s = -(float)SAMPLE_LIMIT;
  return (int32_t)s;
}

static inline float next_wave() {
  switch (mode) {
    case M_TONE: {
      phase += 3000.0 / FS;
      break;
    }
    case M_SWEEP: {
      // Linear 3 -> 20 kHz over 2 s.
      const double f = 3000.0 + 17000.0 * ((double)elapsed / (2.0 * FS));
      phase += f / FS;
      break;
    }
    case M_CHIRP: {
      float v = chirp[chirp_pos];
      if (++chirp_pos >= CHIRP_N) chirp_pos = 0;
      return v;
    }
    default:
      return 0.0f;
  }
  if (phase >= 1.0) phase -= 1.0;
  return sinf(2.0f * (float)M_PI * (float)phase);
}

static void sai2_tx_isr() {
  // FRF is set while the TX FIFO holds 16 words or fewer; add 8 frames (16 words).
  while (I2S2_TCSR & I2S_TCSR_FRF) {
    for (int i = 0; i < 8; i++) {
      float t = (remaining > 0 && mode != M_OFF) ? target : 0.0f;
      if (t > LEVEL_CAP) t = LEVEL_CAP;
      // Fade in over 50 ms, out over 20 ms.
      if (level < t) level = fminf(level + t / (0.050f * FS), t);
      else if (level > t) level = fmaxf(level - LEVEL_CAP / (0.020f * FS), t);
      float w = (level > 0.0f) ? next_wave() * level : 0.0f;
      int32_t s = clamp_sample(w);
      I2S2_TDR0 = (uint32_t)(channel == 1 ? s : 0);  // left
      I2S2_TDR0 = (uint32_t)(channel == 2 ? s : 0);  // right
      if (remaining > 0) remaining--;
      elapsed++;
      if (remaining == 0 && level <= 0.0f && mode != M_OFF) mode = M_OFF;
    }
  }
  if (I2S2_TCSR & I2S_TCSR_FEF) {
    tx_underruns++;
    I2S2_TCSR |= I2S_TCSR_FEF;
  }
  asm volatile("dsb");
}

static void build_chirp() {
  const double f0 = 22000.0, f1 = 55000.0, T = CHIRP_N / FS;
  for (uint32_t n = 0; n < CHIRP_N; n++) {
    const double t = n / FS;
    const double ph = 2.0 * M_PI * (f0 * t + 0.5 * (f1 - f0) / T * t * t);
    float w = 1.0f;
    if (n < TAPER_N) w = 0.5f - 0.5f * cosf((float)M_PI * n / TAPER_N);
    else if (n >= CHIRP_N - TAPER_N) w = 0.5f - 0.5f * cosf((float)M_PI * (CHIRP_N - 1 - n) / TAPER_N);
    chirp[n] = (float)sin(ph) * w;
  }
}

static void dac_begin() {
  CCM_CCGR5 |= CCM_CCGR5_SAI2(CCM_CCGR_ON);
  set_audio_pll(51, 2000, 10000);  // 24 MHz x 51.2 = 1228.8 MHz
  CCM_CSCMR1 = (CCM_CSCMR1 & ~CCM_CSCMR1_SAI2_CLK_SEL_MASK) | CCM_CSCMR1_SAI2_CLK_SEL(2);
  CCM_CS2CDR = (CCM_CS2CDR & ~(CCM_CS2CDR_SAI2_CLK_PRED_MASK | CCM_CS2CDR_SAI2_CLK_PODF_MASK)) |
               CCM_CS2CDR_SAI2_CLK_PRED(5 - 1) | CCM_CS2CDR_SAI2_CLK_PODF(5 - 1);  // /25
  IOMUXC_GPR_GPR1 = (IOMUXC_GPR_GPR1 & ~IOMUXC_GPR_GPR1_SAI2_MCLK3_SEL_MASK) |
                    IOMUXC_GPR_GPR1_SAI2_MCLK_DIR | IOMUXC_GPR_GPR1_SAI2_MCLK3_SEL(0);

  I2S2_TCSR = 0;
  I2S2_TMR = 0;
  I2S2_TCR1 = I2S_TCR1_RFW(16);
  I2S2_TCR2 = I2S_TCR2_SYNC(0) | I2S_TCR2_BCP | I2S_TCR2_BCD | I2S_TCR2_DIV(1) | I2S_TCR2_MSEL(1);
  I2S2_TCR3 = I2S_TCR3_TCE;
  I2S2_TCR4 = I2S_TCR4_FRSZ(1) | I2S_TCR4_SYWD(31) | I2S_TCR4_MF | I2S_TCR4_FSE |
              I2S_TCR4_FSP | I2S_TCR4_FSD;
  I2S2_TCR5 = I2S_TCR5_WNW(31) | I2S_TCR5_W0W(31) | I2S_TCR5_FBT(31);
  I2S2_TCSR = I2S_TCSR_FR;
  for (int i = 0; i < 32; i++) I2S2_TDR0 = 0;

  attachInterruptVector(IRQ_SAI2, sai2_tx_isr);
  NVIC_SET_PRIORITY(IRQ_SAI2, 64);
  NVIC_ENABLE_IRQ(IRQ_SAI2);

  CORE_PIN2_CONFIG = 2;  // SAI2_TX_DATA
  CORE_PIN3_CONFIG = 2;  // SAI2_TX_SYNC
  CORE_PIN4_CONFIG = 2;  // SAI2_TX_BCLK
  I2S2_TCSR = I2S_TCSR_TE | I2S_TCSR_BCE | I2S_TCSR_FRIE;
}

static void start_sound(char m, char ch, char lv) {
  float seconds = (m == 'T') ? 0.8f : 2.0f;
  noInterrupts();
  mode = (m == 'T') ? M_TONE : (m == 'S') ? M_SWEEP : M_CHIRP;
  channel = (ch == '1') ? 1 : 2;
  target = LEVELS[lv - '0'];
  phase = 0.0;
  elapsed = 0;
  chirp_pos = 0;
  remaining = (uint32_t)(seconds * FS);
  interrupts();
}

void setup() {
  pinMode(21, INPUT);
  pinMode(8, INPUT);
  pinMode(6, INPUT);
  build_chirp();
  dac_begin();
  Serial.begin(115200);
}

void loop() {
  static char buf[8];
  static uint8_t n = 0;
  while (Serial.available()) {
    char c = Serial.read();
    if (c != '\n' && c != '\r') {
      if (n < sizeof(buf) - 1) buf[n++] = c;
      continue;
    }
    buf[n] = 0;
    bool ok = n == 3 && (buf[0] == 'T' || buf[0] == 'S' || buf[0] == 'C') &&
              (buf[1] == '1' || buf[1] == '2') && buf[2] >= '0' && buf[2] <= '4';
    if (!ok) {
      if (n > 0) Serial.println("SND unknown command");
    } else if (millis() < SETTLE_MS) {
      Serial.println("SND refused: still settling");
    } else if (mode != M_OFF) {
      Serial.println("SND busy");
    } else {
      start_sound(buf[0], buf[1], buf[2]);
      Serial.printf("SND %c ch%c %.0f%%\n", buf[0], buf[1], LEVELS[buf[2] - '0'] * 100);
      while (mode != M_OFF) {
      }
      Serial.printf("SND done (underruns %lu)\n", (unsigned long)tx_underruns);
    }
    n = 0;
  }
}
