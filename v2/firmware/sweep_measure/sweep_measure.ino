// v2 frequency-range test: play a slow 10 -> 95 kHz sweep on one speaker channel while both
// mics record. The Mac (tools/sweep_measure.py) compares the recording with silence to find how
// high the speaker + mic path still works.
//
// Clocks (README section 7): PLL4 = 24 MHz x 51.2 = 1228.8 MHz.
//   SAI2 (DAC): root /25 = 49.152 MHz, BCLK /4 = 12.288 MHz = 64 x 192 kHz. Pins 2 DIN, 3 LRCK, 4 BCK.
//   SAI1 (mics): root /24 = 51.2 MHz, BCLK = 51.2 / (2 (DIV + 1)): DIV 15 -> 1.6 MHz, DIV 7 -> 3.2 MHz.
//   Mic start-up rule: 1.6 MHz (standard mode) for 200 ms, then 3.2 MHz (ultrasonic mode).
//   Mic clock on pin 21, mic 1 DATA on pin 8, mic 2 DATA on pin 6.
//
// USB packets: same layout as v1 mic_capture (the FIFO-error field carries mic overruns in its low
// 16 bits and DAC underruns/recoveries in its high 16 bits) ("SNR1", 32-byte header, 1024 words interleaved
// mic1/mic2), with header byte 29 = speaker channel playing (0 = silent) and the last u16 =
// sweep frequency in 0.1 kHz at the time the packet was sent (0 when silent).
//
// Commands (one line): "W<ch><lvl>": sweep on channel 1 or 2, lvl 0..6 = 3/6/12/25/35/50/70% FS.
//
// SAFETY: silent at start-up and between commands; 1.5 s settle before any sound; hard cap 70% FS (README section 7 limit)
// (compile-time, every sample clamped); 50 ms fade-in, 20 ms fade-out; each sweep stops by itself;
// one channel at a time; keep both boards on the table, off-head.

#include <Arduino.h>

static constexpr float FS = 192000.0f;
static constexpr float LEVEL_CAP = 0.70f;
static_assert(LEVEL_CAP <= 0.70f, "README section 7: amplitude at or below 0.7 FS");
static const float LEVELS[] = {0.03f, 0.06f, 0.12f, 0.25f, 0.35f, 0.50f, 0.70f};
static constexpr int32_t SAMPLE_LIMIT = (int32_t)(LEVEL_CAP * 2147483647.0f);
static constexpr uint32_t SETTLE_MS = 1500;
static constexpr double F0 = 10000.0, F1 = 95000.0, SWEEP_S = 4.0;

// ---- DAC side -------------------------------------------------------------------------------
static volatile uint8_t playing = 0;        // channel 1/2, 0 = silent
static volatile float target = 0.0f;
static volatile uint32_t remaining = 0;
static volatile uint32_t elapsed = 0;
static float level = 0.0f;
static double phase = 0.0;
static volatile uint32_t tx_underruns = 0;
static volatile uint32_t tx_isr_count = 0;   // watchdog: must keep rising

// ---- mic side -------------------------------------------------------------------------------
static const uint32_t RING_WORDS = 131072;
DMAMEM static uint16_t ring[RING_WORDS];
static volatile uint32_t ring_head = 0, ring_tail = 0;
static volatile uint32_t total_words = 0, dropped_words = 0, fifo_errors = 0;
static volatile uint16_t bclk_khz = 0;
static const uint16_t PKT_WORDS = 1024;
static uint8_t pkt[32 + PKT_WORDS * 2];
static uint32_t seq = 0;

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

static inline double sweep_freq(uint32_t n) {
  double t = n / (double)FS;
  if (t > SWEEP_S) t = SWEEP_S;
  return F0 + (F1 - F0) * t / SWEEP_S;
}

static void tx_recover() {
  // After a TX FIFO underrun the SAI can stop moving data with FRF clear, so the refill
  // interrupt never comes back. Reset the FIFO and clear the flag; the FRF loop refills it.
  tx_underruns++;
  I2S2_TCSR |= I2S_TCSR_FR | I2S_TCSR_FEF;
}

static void sai2_tx_isr() {
  tx_isr_count++;
  if (I2S2_TCSR & I2S_TCSR_FEF) tx_recover();
  while (I2S2_TCSR & I2S_TCSR_FRF) {
    for (int i = 0; i < 8; i++) {
      const uint8_t ch = playing;
      float t = (remaining > 0 && ch) ? target : 0.0f;
      if (t > LEVEL_CAP) t = LEVEL_CAP;
      if (level < t) level = fminf(level + t / (0.050f * FS), t);
      else if (level > t) level = fmaxf(level - LEVEL_CAP / (0.020f * FS), t);
      float w = 0.0f;
      if (level > 0.0f) {
        phase += sweep_freq(elapsed) / FS;
        if (phase >= 1.0) phase -= 1.0;
        w = sinf(2.0f * (float)M_PI * (float)phase) * level;
      }
      const int32_t s = clamp_sample(w);
      I2S2_TDR0 = (uint32_t)(ch == 1 ? s : 0);  // left
      I2S2_TDR0 = (uint32_t)(ch == 2 ? s : 0);  // right
      if (remaining > 0) remaining--;
      elapsed++;
      if (remaining == 0 && level <= 0.0f && ch) playing = 0;
    }
  }
  if (I2S2_TCSR & I2S_TCSR_FEF) tx_recover();
  asm volatile("dsb");
}

static void sai1_rx_isr() {
  while (I2S1_RCSR & I2S_RCSR_FRF) {
    uint32_t head = ring_head;
    for (int i = 0; i < 16; i++) {
      uint16_t w1 = (uint16_t)I2S1_RDR0;
      uint16_t w2 = (uint16_t)I2S1_RDR1;
      uint32_t used = (head - ring_tail) & (RING_WORDS - 1);
      if (used >= RING_WORDS - 2) {
        dropped_words++;
      } else {
        ring[head] = w1;
        ring[head + 1] = w2;
        head = (head + 2) & (RING_WORDS - 1);
      }
    }
    ring_head = head;
    total_words += 16;
  }
  if (I2S1_RCSR & I2S_RCSR_FEF) {
    fifo_errors++;
    I2S1_RCSR |= I2S_RCSR_FEF;
  }
  asm volatile("dsb");
}

static void clocks_begin() {
  CCM_CCGR5 |= CCM_CCGR5_SAI1(CCM_CCGR_ON) | CCM_CCGR5_SAI2(CCM_CCGR_ON);
  set_audio_pll(51, 2000, 10000);  // 1228.8 MHz
  CCM_CSCMR1 = (CCM_CSCMR1 & ~(CCM_CSCMR1_SAI1_CLK_SEL_MASK | CCM_CSCMR1_SAI2_CLK_SEL_MASK)) |
               CCM_CSCMR1_SAI1_CLK_SEL(2) | CCM_CSCMR1_SAI2_CLK_SEL(2);
  CCM_CS1CDR = (CCM_CS1CDR & ~(CCM_CS1CDR_SAI1_CLK_PRED_MASK | CCM_CS1CDR_SAI1_CLK_PODF_MASK)) |
               CCM_CS1CDR_SAI1_CLK_PRED(4 - 1) | CCM_CS1CDR_SAI1_CLK_PODF(6 - 1);  // /24 = 51.2 MHz
  CCM_CS2CDR = (CCM_CS2CDR & ~(CCM_CS2CDR_SAI2_CLK_PRED_MASK | CCM_CS2CDR_SAI2_CLK_PODF_MASK)) |
               CCM_CS2CDR_SAI2_CLK_PRED(5 - 1) | CCM_CS2CDR_SAI2_CLK_PODF(5 - 1);  // /25 = 49.152 MHz
  IOMUXC_GPR_GPR1 = (IOMUXC_GPR_GPR1 & ~(IOMUXC_GPR_GPR1_SAI1_MCLK1_SEL_MASK |
                                         IOMUXC_GPR_GPR1_SAI2_MCLK3_SEL_MASK)) |
                    IOMUXC_GPR_GPR1_SAI1_MCLK_DIR | IOMUXC_GPR_GPR1_SAI1_MCLK1_SEL(0) |
                    IOMUXC_GPR_GPR1_SAI2_MCLK_DIR | IOMUXC_GPR_GPR1_SAI2_MCLK3_SEL(0);
}

static void dac_begin() {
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
  CORE_PIN2_CONFIG = 2;
  CORE_PIN3_CONFIG = 2;
  CORE_PIN4_CONFIG = 2;
  I2S2_TCSR = I2S_TCSR_TE | I2S_TCSR_BCE | I2S_TCSR_FRIE | I2S_TCSR_FEIE;
}

static void mic_set_bclk(uint32_t div) {
  I2S1_RCSR &= ~(I2S_RCSR_RE | I2S_RCSR_BCE);
  while (I2S1_RCSR & (I2S_RCSR_RE | I2S_RCSR_BCE)) {
  }
  I2S1_RCR2 = I2S_RCR2_SYNC(0) | I2S_RCR2_BCP | I2S_RCR2_MSEL(1) | I2S_RCR2_BCD | I2S_RCR2_DIV(div);
  I2S1_RCSR = I2S_RCSR_RE | I2S_RCSR_BCE | I2S_RCSR_FRIE | I2S_RCSR_FR;
  bclk_khz = 51200 / (2 * (div + 1));
}

static void mic_begin() {
  I2S1_RCSR = 0;
  I2S1_RMR = 0;
  I2S1_RCR1 = I2S_RCR1_RFW(15);
  I2S1_RCR3 = I2S_RCR3_RCE_2CH;
  I2S1_RCR4 = I2S_RCR4_FRSZ(1) | I2S_RCR4_SYWD(15) | I2S_RCR4_MF | I2S_RCR4_FSE |
              I2S_RCR4_FSP | I2S_RCR4_FSD;
  I2S1_RCR5 = I2S_RCR5_WNW(15) | I2S_RCR5_W0W(15) | I2S_RCR5_FBT(15);
  CORE_PIN21_CONFIG = 3;
  CORE_PIN8_CONFIG = 3;
  CORE_PIN6_CONFIG = 3;
  IOMUXC_SAI1_RX_DATA0_SELECT_INPUT = 2;
  IOMUXC_SAI1_RX_DATA1_SELECT_INPUT = 1;
  CORE_PIN21_PADCONFIG = IOMUXC_PAD_DSE(6) | IOMUXC_PAD_SPEED(2);
  CORE_PIN8_PADCONFIG = IOMUXC_PAD_HYS | IOMUXC_PAD_PKE;
  CORE_PIN6_PADCONFIG = IOMUXC_PAD_HYS | IOMUXC_PAD_PKE;
  attachInterruptVector(IRQ_SAI1, sai1_rx_isr);
  NVIC_SET_PRIORITY(IRQ_SAI1, 64);
  NVIC_ENABLE_IRQ(IRQ_SAI1);
}

static void put_u32(uint8_t *p, uint32_t v) { memcpy(p, &v, 4); }
static void put_u16(uint8_t *p, uint16_t v) { memcpy(p, &v, 2); }

static void handle_commands() {
  static char buf[8];
  static uint8_t n = 0;
  while (Serial.available()) {
    char c = Serial.read();
    if (c != '\n' && c != '\r') {
      if (n < sizeof(buf) - 1) buf[n++] = c;
      continue;
    }
    bool ok = n == 3 && buf[0] == 'W' && (buf[1] == '1' || buf[1] == '2') && buf[2] >= '0' &&
              buf[2] <= '6';
    if (ok && millis() >= SETTLE_MS && !playing) {
      noInterrupts();
      target = LEVELS[buf[2] - '0'];
      elapsed = 0;
      phase = 0.0;
      remaining = (uint32_t)(SWEEP_S * FS);
      playing = buf[1] - '0';
      interrupts();
    }
    n = 0;
  }
}

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(0);
  clocks_begin();
  dac_begin();
  mic_begin();
  mic_set_bclk(15);  // 1.6 MHz standard mode first
  delay(200);
  mic_set_bclk(7);   // 3.2 MHz ultrasonic mode
}

void loop() {
  static bool was_open = false;
  static uint32_t last_led = 0;
  if (millis() - last_led >= 250) {
    last_led = millis();
    digitalToggle(LED_BUILTIN);
  }
  handle_commands();

  // Watchdog: if the DAC interrupt has not run for 20 ms, the transmitter has stalled.
  static uint32_t last_isr = 0, last_isr_ms = 0;
  if (tx_isr_count != last_isr) {
    last_isr = tx_isr_count;
    last_isr_ms = millis();
  } else if (millis() - last_isr_ms > 20) {
    noInterrupts();
    tx_recover();
    interrupts();
    last_isr_ms = millis();
  }

  bool open = Serial.dtr();
  if (open && !was_open) {
    noInterrupts();
    ring_tail = ring_head;
    dropped_words = 0;
    interrupts();
    seq = 0;
  }
  was_open = open;
  if (!open) {
    ring_tail = ring_head;
    playing = 0;  // nobody listening: no sound
    return;
  }

  uint32_t avail = (ring_head - ring_tail) & (RING_WORDS - 1);
  if (avail < PKT_WORDS) return;

  noInterrupts();
  uint32_t tw = total_words, dw = dropped_words;
  uint32_t fe = (fifo_errors & 0xFFFF) | (tx_underruns << 16);  // low: mic overruns, high: DAC underruns
  uint8_t ch = playing;
  uint32_t el = elapsed;
  interrupts();
  uint16_t f_tenth_khz = ch ? (uint16_t)(sweep_freq(el) / 100.0) : 0;

  memcpy(pkt, "SNR1", 4);
  put_u32(pkt + 4, seq++);
  put_u32(pkt + 8, micros());
  put_u32(pkt + 12, tw);
  put_u32(pkt + 16, dw);
  put_u32(pkt + 20, fe);
  put_u16(pkt + 24, PKT_WORDS);
  put_u16(pkt + 26, bclk_khz);
  pkt[28] = 2;
  pkt[29] = ch;
  put_u16(pkt + 30, f_tenth_khz);
  uint32_t t = ring_tail;
  for (uint16_t i = 0; i < PKT_WORDS; i++) {
    put_u16(pkt + 32 + 2 * i, ring[t]);
    t = (t + 1) & (RING_WORDS - 1);
  }
  ring_tail = t;
  Serial.write(pkt, sizeof(pkt));
}
