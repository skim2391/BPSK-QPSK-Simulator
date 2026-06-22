# BPSK-QPSK-Simulator

## Overview

This project is a digital communication simulator that demonstrates the basic principles of **BPSK (Binary Phase Shift Keying)** and **QPSK (Quadrature Phase Shift Keying)** modulation schemes.

The simulator generates random binary data, modulates the data using BPSK or QPSK, transmits the signal through an **AWGN (Additive White Gaussian Noise)** channel, demodulates the received signal, and evaluates the system performance using **Bit Error Rate (BER)**.

This project was built to strengthen my understanding of digital modulation, wireless communication fundamentals, signal processing, and communication system performance analysis.

---

## Project Goals

The main goals of this project are:

* Understand how binary data is mapped into modulation symbols
* Compare BPSK and QPSK modulation schemes
* Simulate transmission over a noisy channel
* Analyze the effect of noise on received signals
* Calculate and visualize Bit Error Rate (BER)
* Build a portfolio project related to wireless communication and signal processing

---

## Background

### BPSK

BPSK stands for **Binary Phase Shift Keying**. It uses two different phases to represent binary data.

A simple BPSK mapping is:

| Bit | Symbol |
| --- | ------ |
| 0   | -1     |
| 1   | +1     |

Because BPSK uses one bit per symbol, it is simple and robust against noise.

---

### QPSK

QPSK stands for **Quadrature Phase Shift Keying**. It uses four different constellation points to represent two bits per symbol.

A simple QPSK mapping is:

| Bits | Symbol |
| ---- | ------ |
| 00   | 1 + j  |
| 01   | -1 + j |
| 11   | -1 - j |
| 10   | 1 - j  |

Since QPSK carries two bits per symbol, it is more bandwidth-efficient than BPSK.

---

## System Model

The basic communication system follows this flow:

```text
Random Bits
    ↓
Modulation
    ↓
AWGN Channel
    ↓
Demodulation
    ↓
BER Calculation
```

The simulator models a simplified digital communication system where the transmitted signal is affected by Gaussian noise.

---

## Features

* Random bit generation
* BPSK modulation and demodulation
* QPSK modulation and demodulation
* AWGN channel simulation
* BER calculation
* BER vs SNR performance analysis
* Constellation diagram visualization
* Comparison between BPSK and QPSK

---

## Technologies Used

* Python
* NumPy
* Matplotlib

Optional future tools:

* SciPy
* MATLAB
* Jupyter Notebook
* Streamlit for interactive visualization

---

## Project Structure

```text
bpsk-qpsk-simulator/
│
├── README.md
├── main.py
├── requirements.txt
│
├── src/
│   ├── bpsk.py
│   ├── qpsk.py
│   ├── channel.py
│   ├── ber.py
│   └── visualization.py
│
├── notebooks/
│   └── bpsk_qpsk_simulation.ipynb
│
└── results/
    ├── bpsk_constellation.png
    ├── qpsk_constellation.png
    └── ber_curve.png
```

---

## Installation

Clone this repository:

```bash
git clone https://github.com/your-username/bpsk-qpsk-simulator.git
```

Move into the project folder:

```bash
cd bpsk-qpsk-simulator
```

Install the required Python packages:

```bash
pip install -r requirements.txt
```

Example `requirements.txt`:

```text
numpy
matplotlib
```

---

## How to Run

Run the main simulation file:

```bash
python main.py
```

The program will:

1. Generate random binary data
2. Apply BPSK or QPSK modulation
3. Add Gaussian noise
4. Demodulate the received signal
5. Calculate BER
6. Plot constellation diagrams and BER curves

---

## Example Simulation Flow

```python
import numpy as np

num_bits = 10000
snr_db = 10

bits = np.random.randint(0, 2, num_bits)

# Modulate
symbols = bpsk_modulate(bits)

# Pass through AWGN channel
received_signal = add_awgn_noise(symbols, snr_db)

# Demodulate
detected_bits = bpsk_demodulate(received_signal)

# Calculate BER
ber = calculate_ber(bits, detected_bits)

print("BER:", ber)
```

---

## Expected Results

As SNR increases, the Bit Error Rate should decrease.

At low SNR, the received constellation points are spread out because of strong noise.
At high SNR, the constellation points become more concentrated near the ideal symbol locations.

Expected behavior:

```text
Low SNR  → High noise → High BER
High SNR → Low noise  → Low BER
```

---

## BPSK Constellation

BPSK has two constellation points:

```text
-1        +1
```

The receiver decides the transmitted bit based on whether the received value is closer to `-1` or `+1`.

---

## QPSK Constellation

QPSK has four constellation points:

```text
        01      00

        11      10
```

Each symbol represents two bits, which makes QPSK more bandwidth-efficient than BPSK.

---

## BER Analysis

BER stands for **Bit Error Rate**.

It is calculated as:

```text
BER = Number of Incorrect Bits / Total Number of Transmitted Bits
```

BER is one of the most important performance metrics in digital communication systems.

This simulator compares how BPSK and QPSK perform under different SNR values.

---

## What I Learned

Through this project, I practiced:

* Digital modulation concepts
* Signal constellation analysis
* Noise modeling using AWGN
* BER performance evaluation
* Python-based simulation
* Data visualization with Matplotlib
* Communication system design flow

This project helped me connect theoretical communication concepts with practical simulation results.

---

## Future Improvements

Possible future improvements include:

* Add theoretical BER curves
* Add 8-PSK and 16-QAM modulation
* Add real-time constellation visualization
* Add pulse shaping filters
* Add carrier frequency offset simulation
* Add timing error simulation
* Build an interactive web app version
* Compare simulated BER with theoretical BER

---

## Relevance to Wireless Communication

BPSK and QPSK are fundamental modulation techniques used in many wireless communication systems.

Understanding these schemes is important for studying:

* Wireless communication
* Digital signal processing
* RF systems
* 4G/5G communication
* Software-defined radio
* Modem system design

This project is a starting point for deeper study in wireless systems, DSP, and communication engineering.

---

## Author

**Seonwoo Kim**
Electrical Engineering Student
Georgia Institute of Technology

Interested in wireless communication, signal processing, networking, and communication system engineering.

---

## License

This project is for educational and portfolio purposes.
