import numpy as np
import matplotlib.pyplot as plt
from math import erfc, sqrt

def generate_bits(num_bits):
    # Generate a random sequence of bits (0s and 1s).
    return np.random.randint(0, 2, num_bits)

def bpsk_modulation(bits):
    # bit 0 -> +1, bit 1 -> -1
    return 1 - 2 * bits

def add_awgn_noise(symbols, ebn0_db):
    ebn0_linear = 10 ** (ebn0_db / 10)

    noise_variance = 1 / (2 * ebn0_linear)
    noise = np.sqrt(noise_variance) * np.random.randn(len(symbols))

    return symbols + noise

def bpsk_demodulation(received_symbols):

    return (received_symbols < 0).astype(int)

def calculate_ber(original_bits, detected_bits):
    errors = np.sum(original_bits != detected_bits)
    return errors / len(original_bits)

def main():
    num_bits = 100000
    ebn0_db_values = np.arange(0, 11, 1)

    ber_values = []
    theory_ber = []

    for ebn0_db in ebn0_db_values:
        bits = generate_bits(num_bits)
        symbols = bpsk_modulation(bits)
        received = add_awgn_noise(symbols, ebn0_db)
        detected_bits = bpsk_demodulation(received)

        ber = calculate_ber(bits, detected_bits)
        ber_values.append(ber)
    
        ebn0_linear = 10 ** (ebn0_db / 10)
        ber_theory = 0.5 * erfc(sqrt(ebn0_linear))
        theory_ber.append(ber_theory)

        print(f"Eb/N0 = {ebn0_db} dB, "
              f"Simulation BER = {ber}, "
              f"Theory BER = {ber_theory}")
    
    plt.semilogy(ebn0_db_values, ber_values, marker = 'o', label = 'Simulation')
    plt.semilogy(ebn0_db_values, theory_ber, linestyle = '--', label = 'Theory')
    plt.xlabel('Eb/N0 (dB)')
    plt.ylabel('Bit Error Rate (BER)')
    plt.title('BPSK BER over AWGN Channel')
    plt.grid(True, which='both')
    plt.legend()
    plt.show()

if __name__ == "__main__":
    main()