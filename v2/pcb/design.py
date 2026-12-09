"""Sonar rig v2: parts, nets and placement for the three boards (single source).

Plain Python data, no KiCad import, so any script can read it.
Coordinates are mm, board top-left = (0, 0), x right, y down (KiCad convention).
rot is KiCad orientation in degrees (counter-clockwise on screen).
side "B" = bottom layer. All bottom parts are DNP or bare test pads, so JLC assembles one side only.

Each part: ref, value, footprint, LCSC number ("" = none), pad->net map, x, y, rot, side, dnp.
The tables in v2/README.md section 4 are the specification; review.md checks this file against them.
"""

R0805 = "Resistor_SMD:R_0805_2012Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
L0805 = "Inductor_SMD:L_0805_2012Metric"
R0402 = "Resistor_SMD:R_0402_1005Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
TP = "TestPoint:TestPoint_Pad_D1.0mm"
HDR = "Connector_PinSocket_2.54mm:PinSocket_1x14_P2.54mm_Vertical"
JST6 = "Connector_JST:JST_SH_SM06B-SRSS-TB_1x06-1MP_P1.00mm_Horizontal"
JST4 = "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal"
TSSOP20 = "Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm"
SOIC14 = "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm"
SOT235 = "Package_TO_SOT_SMD:SOT-23-5"
L1210 = "Inductor_SMD:L_1210_3225Metric"
SOD123 = "Diode_SMD:D_SOD-123"
MIC = "sonar:Knowles_SPH0641LU4H-1"
SPK = "sonar:USound_UA-C0503-3T"

# LCSC numbers (JLC library; "Basic" parts have no setup fee). Checked against the JLC parts database 2026-12-09.
LCSC = {
    ("R0805", "0"): "C17477", ("R0805", "10"): "C17415", ("R0805", "33"): "C17634",
    ("R0805", "47"): "C17714", ("R0805", "470"): "C17710", ("R0805", "10k"): "C17414",
    ("R0805", "100k"): "C149504", ("R0805", "1M"): "C17514", ("R0402", "0"): "C17168",
    ("C0805", "100nF"): "C49678", ("C0805", "10uF"): "C15850", ("C0805", "1uF"): "C28323",
    ("C0805", "2.2uF"): "C377773", ("C0805", "2.2nF C0G"): "C28260", ("C0805", "22pF C0G"): "C1804",
    ("C0805", "10nF"): "C1710", ("L0805", "600R@100MHz"): "C1017",
    ("C1206", "100nF C0G"): "C97946",
}
FPKEY = {R0805: "R0805", C0805: "C0805", L0805: "L0805", R0402: "R0402", C1206: "C1206"}


class Part:
    def __init__(self, ref, value, fp, pads, x, y, rot=0, side="F", dnp=False, lcsc=None):
        self.ref, self.value, self.fp, self.pads = ref, value, fp, pads
        self.x, self.y, self.rot, self.side, self.dnp = x, y, rot, side, dnp
        self.lcsc = lcsc if lcsc is not None else LCSC.get((FPKEY.get(fp, ""), value), "")


def two(ref, value, fp, n1, n2, x, y, rot=0, side="F", dnp=False, lcsc=None):
    """2-pin part: pad 1 -> n1, pad 2 -> n2. rot 0: pad 1 left; rot 90: pad 1 below; 180: pad 1 right; 270: pad 1 above."""
    return Part(ref, value, fp, {"1": n1, "2": n2}, x, y, rot, side, dnp, lcsc)


def tp(ref, net, x, y, side="B"):
    return Part(ref, net, TP, {"1": net}, x, y, 0, side, False, "")


# ---------------------------------------------------------------- main board
MAIN_W, MAIN_H = 66.0, 20.0
ROW_T, ROW_B = 2.38, 17.62       # Teensy header rows (0.6" apart, centred on the 20 mm board)
X0 = 1.27                        # header pin 1 (USB end at x = 0)


def hx(i):
    """x of Teensy header position i (1 = USB end)."""
    return X0 + 2.54 * (i - 1)


# JT1 = bottom row seen from the top with USB on the left: GND, 0, 1, 2, ... 12
# JT2 = top row: VIN, GND, 3.3V, 23, 22, 21, ... 13
JT1_NETS = {"1": "GND", "4": "I2S_DIN", "5": "I2S_LRCK", "6": "I2S_BCK", "8": "PDM_DATA2", "10": "PDM_DATA1"}
JT2_NETS = {"1": "+5V", "2": "GND", "3": "+3V3", "6": "PDM_CLK_RAW"}
for i in range(1, 15):
    JT1_NETS.setdefault(str(i), "")
    JT2_NETS.setdefault(str(i), "")

U1_NETS = {"1": "+3V3A", "2": "CAPP", "3": "GND", "4": "CAPM", "5": "VNEG", "6": "OUTL", "7": "OUTR",
           "8": "+3V3A", "9": "GND", "10": "GND", "11": "GND", "12": "GND", "13": "I2S_BCK", "14": "I2S_DIN",
           "15": "I2S_LRCK", "16": "GND", "17": "XSMT", "18": "LDOO", "19": "GND", "20": "+3V3"}
U2_NETS = {"1": "AOUT", "2": "AOUT", "3": "AP", "4": "+5V", "5": "VMID", "6": "BN", "7": "BOUT",
           "8": "COUT", "9": "COUT", "10": "CP", "11": "GND", "12": "VMID", "13": "DN", "14": "DOUT"}
U3_NETS = {"1": "SW", "2": "GND", "3": "FB", "4": "+5V", "5": "+5V"}   # TPS61040: 1 SW, 2 GND, 3 FB, 4 EN, 5 VIN
J1_NETS = {"1": "+3V3", "2": "GND", "3": "PDM_CLK", "4": "GND", "5": "PDM_DATA1", "6": "PDM_DATA2", "MP": "GND"}
J2_NETS = {"1": "SPK1P", "2": "SPK1N", "3": "SPK2P", "4": "SPK2N", "MP": ""}

JX = MAIN_W - 3.075   # connector origin: front of the housing 0.5 mm inside the right edge

MAIN = [
    Part("JT1", "Teensy 4.0 header 1x14 8.5mm", HDR, JT1_NETS, X0, ROW_B, 90, lcsc="C2897377"),
    Part("JT2", "Teensy 4.0 header 1x14 8.5mm", HDR, JT2_NETS, X0, ROW_T, 90, lcsc="C2897377"),

    # DAC, rotated 180: digital pins 11-20 face left, analog pins 1-10 face right (toward the driver)
    Part("U1", "PCM5102APWR", TSSOP20, U1_NETS, 20.0, 10.0, 180, lcsc="C107671"),
    two("C10", "100nF", C0805, "LDOO", "GND", 15.0, 11.7, 90),
    two("C9", "1uF", C0805, "LDOO", "GND", 13.0, 11.7, 90),
    two("C12", "100nF", C0805, "GND", "+3V3", 15.4, 14.75, 0),
    two("C11", "10uF", C0805, "+3V3", "GND", 18.9, 14.75, 0),
    two("R3", "10k", R0805, "+3V3", "XSMT", 11.0, 11.7, 90),
    two("C8", "100nF", C0805, "+3V3A", "GND", 24.9, 6.9, 90),
    two("C7", "10uF", C0805, "+3V3A", "GND", 26.9, 6.9, 90),
    two("C3", "2.2uF", C0805, "CAPP", "CAPM", 24.9, 12.1, 90),
    two("C4", "2.2uF", C0805, "GND", "VNEG", 26.9, 12.1, 90),
    two("C2", "100nF", C0805, "+3V3A", "GND", 25.4, 14.85, 0),
    two("C1", "10uF", C0805, "+3V3A", "GND", 29.0, 14.85, 0),
    two("R1", "470", R0805, "OUTL", "DAC_L", 30.6, 10.6, 0),
    two("R2", "470", R0805, "OUTR", "DAC_R", 30.6, 8.5, 0),
    two("C5", "2.2nF C0G", C0805, "GND", "DAC_L", 33.9, 12.2, 90),
    two("C6", "2.2nF C0G", C0805, "DAC_R", "GND", 33.9, 7.0, 90),
    two("FB1", "600R@100MHz", L0805, "+3V3", "+3V3A", 30.0, 5.15, 0),
    two("RFB1", "0", R0805, "+3V3", "+3V3A", 30.0, 5.15, 0, side="B", dnp=True),

    # mic clock: 33 R series termination at the source (Teensy pin 21).
    # No R21/R22 on the data lines: the mic drives DATA, so a series resistor here (receiving end) does nothing.
    two("R20", "33", R0805, "PDM_CLK_RAW", "PDM_CLK", 15.5, 5.2, 0),

    # speaker driver (U2 rotated 90: pins 1-7 along the bottom, 14-8 along the top, pin 1 / 14 at the left end)
    Part("U2", "OPA4350UA/2K5", SOIC14, U2_NETS, 45.0, 10.0, 90, lcsc="C529551"),
    two("R18", "0", R0805, "DAC_L", "DACL_S", 38.4, 11.9, 0),
    two("R19", "0", R0805, "DAC_R", "DACR_S", 38.4, 8.1, 0),
    two("C16", "1uF", C0805, "DACL_S", "AP", 38.6, 14.9, 0),
    two("C17", "1uF", C0805, "DACR_S", "CP", 38.6, 5.1, 0),
    two("R9", "47", R0805, "AOUT", "S1P_I", 42.1, 14.9, 0),
    two("C14", "100nF", C0805, "+5V", "GND", 45.6, 14.9, 0),
    two("R10", "47", R0805, "BOUT", "S1N_I", 49.1, 14.9, 180),
    two("R15", "47", R0805, "DOUT", "S2N_I", 42.1, 5.1, 0),
    two("R11", "100k", R0805, "CP", "VMID", 45.6, 5.1, 0),
    two("R14", "47", R0805, "COUT", "S2P_I", 49.1, 5.1, 180),
    two("R7", "10k", R0805, "AOUT", "BN", 42.1, 17.6, 0),
    two("R8", "10k", R0805, "BN", "BOUT", 45.6, 17.6, 0),
    two("C18", "22pF C0G", C0805, "BN", "BOUT", 49.1, 17.6, 0, dnp=True),
    two("C13", "10uF", C0805, "+5V", "GND", 38.6, 17.6, 0),
    two("R6", "100k", R0805, "AP", "VMID", 52.6, 17.6, 0),
    two("R12", "10k", R0805, "COUT", "DN", 45.6, 2.4, 180),
    two("R13", "10k", R0805, "DN", "DOUT", 42.1, 2.4, 180),
    two("C19", "22pF C0G", C0805, "DN", "DOUT", 38.6, 2.4, 180, dnp=True),
    two("R4", "10k", R0805, "+5V", "VMID", 49.1, 2.4, 0),
    two("R5", "10k", R0805, "VMID", "GND", 52.6, 2.4, 0),
    two("C15", "10uF", C0805, "VMID", "GND", 53.0, 10.0, 90),
    two("R9B", "0", R0805, "S1P_I", "SPK1P", 55.6, 14.9, 90),
    two("R10B", "0", R0805, "S1N_I", "SPK1N", 57.6, 14.9, 90),
    two("R14B", "0", R0805, "S2P_I", "SPK2P", 55.6, 5.1, 270),
    two("R15B", "0", R0805, "S2N_I", "SPK2N", 57.6, 5.1, 270),

    Part("J2", "SM04B-SRSS-TB", JST4, J2_NETS, JX, 5.0, 90, lcsc="C160404"),
    Part("J1", "SM06B-SRSS-TB", JST6, J1_NETS, JX, 14.7, 90, lcsc="C160405"),

    # ---- bottom side, all DNP: Zobels, speaker bias, 10 V boost (README section 4, "Speaker bias")
    two("R16", "10", R0805, "SPK1P", "Z1", 56.6, 17.8, 0, side="B", dnp=True),
    two("C20", "10nF", C0805, "Z1", "SPK1N", 56.6, 15.6, 0, side="B", dnp=True),
    two("R17", "10", R0805, "SPK2P", "Z2", 56.6, 2.2, 0, side="B", dnp=True),
    two("C21", "10nF", C0805, "Z2", "SPK2N", 56.6, 4.4, 0, side="B", dnp=True),
    two("RB1", "1M", R0805, "VBIAS", "SPK1P", 52.0, 15.6, 0, side="B", dnp=True),
    two("RB2", "1M", R0805, "SPK1N", "GND", 52.0, 17.8, 0, side="B", dnp=True),
    two("RB3", "1M", R0805, "VBIAS", "SPK2P", 52.0, 4.4, 0, side="B", dnp=True),
    two("RB4", "1M", R0805, "SPK2N", "GND", 52.0, 2.2, 0, side="B", dnp=True),
    Part("U3", "TPS61040DBVR", SOT235, U3_NETS, 4.6, 9.0, 0, side="B", dnp=True, lcsc="C7722"),
    two("L1", "10uH", L1210, "+5V", "SW", 4.6, 13.2, 0, side="B", dnp=True),
    Part("D1", "SS14 / MBR0530", SOD123, {"1": "VBST", "2": "SW"}, 9.6, 13.2, 0, side="B", dnp=True, lcsc=""),
    two("RF1", "1M", R0805, "VBST", "FB", 9.6, 9.0, 90, side="B", dnp=True),
    two("RF2", "140k", R0805, "FB", "GND", 11.6, 9.0, 90, side="B", dnp=True),
    two("C22", "10uF", C0805, "+5V", "GND", 4.6, 5.6, 0, side="B", dnp=True),
    two("C23", "1uF", C0805, "VBST", "GND", 13.6, 9.0, 90, side="B", dnp=True),
    two("RF", "10k", R0805, "VBST", "VBIAS", 14.0, 13.2, 0, side="B", dnp=True),
    two("CF", "1uF", C0805, "VBIAS", "GND", 17.8, 13.2, 0, side="B", dnp=True),

    # ---- test pads, bottom side
    tp("TP1", "+5V", 21.0, 5.0), tp("TP2", "+3V3", 23.0, 5.0), tp("TP3", "+3V3A", 25.0, 5.0),
    tp("TP4", "GND", 27.0, 5.0), tp("TP5", "VMID", 31.5, 7.5), tp("TP6", "VBIAS", 21.0, 13.6),
    tp("TP7", "DAC_L", 33.5, 9.5), tp("TP8", "DAC_R", 31.5, 9.5),
    tp("TP9", "AOUT", 42.0, 9.3), tp("TP10", "BOUT", 48.0, 9.3), tp("TP11", "COUT", 48.0, 11.3),
    tp("TP12", "DOUT", 42.0, 11.3), tp("TP13", "I2S_BCK", 23.0, 9.0), tp("TP14", "PDM_CLK", 27.0, 10.0),
    tp("TP15", "PDM_DATA1", 29.0, 12.4), tp("TP16", "PDM_DATA2", 27.0, 12.4), tp("TP17", "GND", 45.0, 10.3),
]

# ---------------------------------------------------------------- mic board
# 22 x 7 mm. J1 centred on the top edge, cable leaving upward. Mics 15 mm apart.
# No series resistor on CLK here: a series resistor only helps at the source end (R20 on the main board).
SMALL_W, SMALL_H = 22.0, 7.0
SJY = 2.775 + 0.3       # connector origin: mounting pads 0.3 mm inside the top edge (housing front at 0.5 mm)
MY = 1.55               # mic port y (rot 180: pads and body below the port, 100 nF below the body)
MIC_BOARD = [
    Part("J1", "SM06B-SRSS-TB", JST6,
         {"1": "VDD", "2": "GND", "3": "CLK", "4": "GND", "5": "DATA1", "6": "DATA2", "MP": "GND"},
         11.0, SJY, 180, lcsc="C160405"),
    Part("M1", "SPH0641LU4H-1", MIC, {"1": "DATA1", "2": "GND", "3": "GND", "4": "CLK", "5": "VDD"},
         3.5, MY, 180, lcsc="C2879853"),
    Part("M2", "SPH0641LU4H-1", MIC, {"1": "DATA2", "2": "GND", "3": "GND", "4": "CLK", "5": "VDD"},
         18.5, MY, 180, lcsc="C2879853"),
    two("C1", "100nF C0G", C1206, "VDD", "GND", 3.5, 5.6, 0),
    two("C2", "100nF C0G", C1206, "VDD", "GND", 18.5, 5.6, 0),
    tp("TP1", "CLK", 9.0, 2.6), tp("TP2", "DATA1", 11.0, 2.6), tp("TP3", "DATA2", 13.0, 2.6),
]

# ---------------------------------------------------------------- speaker board
# 22 x 7 mm, ENIG. Speakers rotated 90: (+) pad on the left, (-) on the right.
# SP1 is on the right so J1 pins 1-2 reach it without a crossing; SP2 on the left.
SPK_BOARD = [
    Part("J1", "SM04B-SRSS-TB", JST4, {"1": "SPK1P", "2": "SPK1N", "3": "SPK2P", "4": "SPK2N", "MP": ""},
         11.0, SJY, 180, lcsc="C160404"),
    Part("SP1", "UA-C0503-3T", SPK, {"1": "SPK1P", "2": "SPK1N"}, 18.5, 3.5, 90, lcsc=""),
    Part("SP2", "UA-C0503-3T", SPK, {"1": "SPK2P", "2": "SPK2N"}, 3.5, 3.5, 90, lcsc=""),
]

BOARDS = {
    "main": dict(parts=MAIN, w=MAIN_W, h=MAIN_H, thick=1.6, panel=False),
    "mic": dict(parts=MIC_BOARD, w=SMALL_W, h=SMALL_H, thick=0.8, panel=True),
    "speaker": dict(parts=SPK_BOARD, w=SMALL_W, h=SMALL_H, thick=0.8, panel=True),
}

# Small boards ship as a panel of 2 inside a frame (5 mm rails top/bottom for the assembly line, 3 mm sides),
# each board held by one 5 mm mouse-bite tab at each short end. 7 mm is below JLC's 10 mm assembly minimum,
# so the boards cannot be assembled singly. Second copy: references and nets get the suffix "_2".
PANEL = dict(n=2, rail=5.0, side=3.0, gap=2.0, tab=5.0)


def copies(name):
    """(dx, dy, suffix) of each board instance on the fabricated board."""
    spec = BOARDS[name]
    if not spec["panel"]:
        return [(0.0, 0.0, "")]
    pn = PANEL
    return [(pn["side"] + pn["gap"], pn["rail"] + pn["gap"] + i * (spec["h"] + pn["gap"]), "" if i == 0 else f"_{i + 1}")
            for i in range(pn["n"])]


def fab_size(name):
    spec = BOARDS[name]
    if not spec["panel"]:
        return spec["w"], spec["h"]
    pn = PANEL
    return spec["w"] + 2 * (pn["side"] + pn["gap"]), 2 * pn["rail"] + pn["n"] * spec["h"] + (pn["n"] + 1) * pn["gap"]

POWER_NETS = {"+5V", "+3V3", "+3V3A", "GND", "VDD", "SW", "VBST"}
