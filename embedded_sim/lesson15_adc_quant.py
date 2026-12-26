# Copyright (C) 2026 Diptopal Basu <embeddedfreedom>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#

"""Lesson 15: quantization, FFT, SNR, and ENOB for an ideal 12-bit ADC."""
import numpy as np
import matplotlib.pyplot as plt

fs = 10_000.0
n = 4096
bits = 12
vref = 3.3
lsb = vref / 2**bits
bin_index = 384
fin = bin_index * fs / n

t = np.arange(n) / fs
amplitude = vref / 2 - 1.5 * lsb
x = vref / 2 + amplitude * np.sin(2 * np.pi * fin * t)
code = np.clip(np.round(x / lsb), 0, 2**bits - 1)
xq = code * lsb
err = xq - x

signal_rms = amplitude / np.sqrt(2)
err_rms = err.std()
snr = 20 * np.log10(signal_rms / err_rms)
enob = (snr - 1.76) / 6.02

q_rms = lsb / np.sqrt(12)
snr_ideal = 20 * np.log10((vref / 2 / np.sqrt(2)) / q_rms)

print(f"fin = {fin:.3f} Hz, bin = {bin_index}, cycles = {fin*n/fs:.0f}")
print(f"LSB = {lsb*1e3:.4f} mV")
print(f"quantization noise = {q_rms*1e3:.4f} mV rms")
print(f"measured error rms = {err_rms*1e3:.4f} mV rms")
print(f"SNR (time domain) = {snr:.2f} dB")
print(f"ENOB = {enob:.2f} bits")
print(f"ideal SNR for full-scale sine = {snr_ideal:.2f} dB")

# Rectangular-window FFT: the tone is exactly on a bin.
spec = np.abs(np.fft.rfft(xq - xq.mean())) / (n / 2)
freq = np.fft.rfftfreq(n, 1 / fs)
peak = int(round(fin / (fs / n)))
signal = spec[peak]
noise_bins = np.ones_like(spec, dtype=bool)
noise_bins[0] = False
noise_bins[max(0, peak - 2):peak + 3] = False
noise = np.sqrt(np.sum(spec[noise_bins]**2))
print(f"FFT signal bin amplitude = {signal:.4f} V peak")
print(f"FFT noise+distortion rms = {noise:.6f} V rms")
print(f"SNR from FFT = {20*np.log10(signal/np.sqrt(2)/noise):.2f} dB")

avg = xq.reshape(-1, 16).mean(axis=1)
print(f"16x average noise (ideal random) = {q_rms/np.sqrt(16)*1e3:.4f} mV rms")

plt.figure(figsize=(8, 4))
plt.plot(freq[1:], 20 * np.log10(spec[1:] / signal + 1e-12))
plt.xlim(0, fs / 2)
plt.ylim(-140, 5)
plt.xlabel("Frequency (Hz)")
plt.ylabel("Relative magnitude (dB)")
plt.title("12-bit quantized sine, rectangular window")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("lesson15_adc_fft.png", dpi=150)
print("wrote lesson15_adc_fft.png")
