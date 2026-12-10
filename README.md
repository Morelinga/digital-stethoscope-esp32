# Digital Stethoscope (Estetoscópio Digital)

Proof-of-concept digital stethoscope developed at the Department of Physics and Astronomy, Faculty of Sciences of the University of Porto (**DFA @ FCUP**).

**Authors:**
- **Diogo Silva**
- **João Rodrigues**
- **Miguel Pedroso**

---

## Overview

Traditional acoustic stethoscopes require physical proximity, rely on subjective interpretation, lack digital records, and are sensitive to external noise. This project implements a portable digital stethoscope prototype that:

1. Captures cardiac acoustic vibrations using a $20\text{ mm}$ piezoelectric transducer.
2. Conditions the analog signal through amplification, filtering, DC offsetting, and diode clipping.
3. Digitizes and streams samples wirelessly via an **ESP32** over Wi-Fi (UDP).
4. Visualizes the real-time waveform, estimates heart rate (**BPM**), and exports `.wav` audio in **LabVIEW**.

Presentation slides are available in [`docs/LAC.pdf`](docs/LAC.pdf).

---

## Physical & Mathematical Model

The signal conditioning pipeline transforms low-amplitude piezoelectric vibrations into a unipolar voltage within the ESP32 12-bit ADC input range:

1. **Amplification Stage (`uA741`, $\pm 12\text{ V}$):**
   Non-inverting operational amplifier configuration with input resistor $R_1 = 1.02\text{ M}\Omega$, feedback resistor $R_3 = 55.17\text{ k}\Omega$, and ground resistor $R_2 = 3.88\text{ k}\Omega$:
   $$G = 1 + \frac{R_3}{R_2} = 1 + \frac{55.17\text{ k}\Omega}{3.88\text{ k}\Omega} \approx 15.22$$

2. **Filtering Stage:**
   Passive RC network ($C_1 = 330\text{ nF}$, $R_4 = 21.68\text{ k}\Omega$, $R_5 = 1.77\text{ k}\Omega$, $C_2 = 330\text{ nF}$) to attenuate DC drift and high-frequency noise outside the cardiac band.

3. **DC Offset Stage (`uA741`, $\pm 12\text{ V}$):**
   Voltage divider from $3.3\text{ V}$ ($R_7 = 39.48\text{ k}\Omega$, $R_6 = 3.26\text{ k}\Omega$) buffered by a unity-gain voltage follower to shift the AC cardiac signal into a positive operating region.

4. **Clipping / Protection Stage:**
   Two opposing series strings of four diodes ($D_1\text{–}D_4$ and $D_5\text{–}D_8$) with $R_8 = 3.25\text{ k}\Omega$ tied to $3.3\text{ V}$ to clamp voltage excursions and protect the ESP32 ADC pin.

5. **Digital Acquisition & Streaming (ESP32 MicroPython):**
   - [`firmware/esp32_udp_streamer.py`](firmware/esp32_udp_streamer.py) samples `ADC(Pin(36))` (`ADC.ATTN_6DB`) every `dt_ms = 1` ms in batches of 100 samples, gated by a pull-up switch on `Pin(27)`.
   - Transmits comma-separated ADC values over UDP (`AF_INET`, `SOCK_DGRAM`) to the host IP on port `80`.
   - The LabVIEW host applies a 15-term Spencer filter, estimates BPM, and records `.wav` files.

### Circuit Schematic & Hardware Setup

![Circuit Schematic](docs/schematics/circuit_schematic.jpeg)

![Breadboard Assembly](docs/schematics/breadboard_assembly.jpeg)

![Lab Bench Setup](docs/schematics/lab_bench_setup.jpeg)

---

## Repository Structure

```text
estetoscopio/
├── docs/
│   ├── LAC.pdf                            # Project presentation slides
│   └── schematics/
│       ├── breadboard_assembly.jpeg       # Breadboard hardware prototype
│       ├── circuit_schematic.jpeg         # Full 4-stage analog front-end schematic
│       └── lab_bench_setup.jpeg           # Full bench test setup
├── firmware/
│   └── esp32_udp_streamer.py              # MicroPython ADC + UDP acquisition script
├── results/
│   ├── labview_block_diagram_init.png     # LabVIEW initialization block diagram
│   ├── labview_block_diagram_loop.png     # LabVIEW acquisition & Spencer filter loop
│   ├── labview_ui_config.png              # LabVIEW front panel (Configuration tab)
│   ├── labview_ui_graph.png               # LabVIEW front panel (Waveform & BPM tab)
│   ├── labview_ui_packet.png              # LabVIEW front panel (UDP packet tab)
│   ├── labview_waveform.jpeg              # Real-time cardiac waveform in LabVIEW
│   ├── oscilloscope_stage1.jpeg           # Oscilloscope capture (initial stage)
│   └── oscilloscope_stage2.jpeg           # Oscilloscope capture (amplified/filtered)
├── .gitignore
└── README.md
```

---

## Setup Instructions

1. **Hardware:** Assemble the piezoelectric sensor and the 4-stage analog front-end ($\pm 12\text{ V}$ dual supply for the `uA741` op-amps, $3.3\text{ V}$ reference), and connect the clipped output to **ESP32 GPIO 36** (`ADC1_CH0`).
2. **ESP32 Firmware:** Flash MicroPython to the ESP32, update `SSID`, `PWRD`, and `server_ip` in [`firmware/esp32_udp_streamer.py`](firmware/esp32_udp_streamer.py), and upload it to the board as `main.py`.
3. **Host Interface:** Open the LabVIEW receiver VI, configure the listening UDP port and output `.wav` path, and start acquisition.

---

## Results & Output Plots

### Oscilloscope Signal Conditioning

| Stage 1 (Initial Signal) | Stage 2 (Amplified & Filtered) |
| :---: | :---: |
| ![Oscilloscope Stage 1](results/oscilloscope_stage1.jpeg) | ![Oscilloscope Stage 2](results/oscilloscope_stage2.jpeg) |

### LabVIEW Real-Time Cardiac Waveform & Interface

![LabVIEW Cardiac Waveform](results/labview_waveform.jpeg)

| Waveform & BPM | UDP Packet Monitor | Configuration |
| :---: | :---: | :---: |
| ![LabVIEW Graph UI](results/labview_ui_graph.png) | ![LabVIEW Packet UI](results/labview_ui_packet.png) | ![LabVIEW Config UI](results/labview_ui_config.png) |

### LabVIEW Block Diagrams

![LabVIEW Block Diagram - Initialization](results/labview_block_diagram_init.png)

![LabVIEW Block Diagram - Acquisition Loop](results/labview_block_diagram_loop.png)
