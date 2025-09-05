import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

# === Set global font style, size, and color ===
plt.rcParams.update({
    'font.family': 'Arial',
    'font.size': 14,
    'text.color': 'black',
    'axes.labelcolor': 'black',
    'xtick.color': 'black',
    'ytick.color': 'black',
    'axes.titlesize': 16,
    'axes.titleweight': 'bold',
    'axes.labelsize': 15,
    'xtick.labelsize': 13,
    'ytick.labelsize': 13,
    'legend.fontsize': 14
})

# === Read .xvg file ===
def read_xvg(filename):
    time_fs = []
    distance = []
    with open(filename, 'r') as f:
        for line in f:
            if line.startswith(('@', '#')):
                continue
            parts = line.strip().split()
            if len(parts) >= 2:
                time_fs.append(float(parts[0]))
                distance.append(float(parts[1]))
    return np.array(time_fs), np.array(distance)

# === Perform Fourier analysis ===
def fourier_analysis(distance, time_fs):
    dt_fs = np.mean(np.diff(time_fs))
    dt_s = dt_fs * 1e-15
    N = len(distance)

    signal = distance - np.mean(distance)
    fft_vals = np.fft.fft(signal)
    power = np.abs(fft_vals)**2 / N
    freqs_hz = np.fft.fftfreq(N, d=dt_s)
    freqs_thz = freqs_hz / 1e12

    mask = freqs_thz > 0
    return freqs_thz[mask], power[mask]

# === Plot log-log PSD with offsets and fits (no alpha in legend) ===
def plot_log_log_fourier(spectra, labels=None, excel_file="fft_tune.xlsx",
                         offset_factor=1e3, fit_min=0.2, output_png="PSD_tune.png"):
    plt.figure(figsize=(9, 6))
    writer = pd.ExcelWriter(excel_file, engine='openpyxl')

    for i, (freqs_thz, power) in enumerate(spectra):
        # Offset for separation
        offset_mult = offset_factor ** i
        offset_power = power * offset_mult

        # Plot PSD curve (legend without alpha)
        label = labels[i] if labels and i < len(labels) else f"Series_{i+1}"
        plt.loglog(freqs_thz, offset_power, lw=2, label=label)

        # === Fit power-law for f >= fit_min ===
        mask_fit = freqs_thz > fit_min
        freqs_fit = freqs_thz[mask_fit]
        power_fit = power[mask_fit]

        if len(freqs_fit) > 1:
            log_freqs = np.log10(freqs_fit)
            log_power = np.log10(power_fit)
            slope, intercept = np.polyfit(log_freqs, log_power, 1)
            fitted_power = 10 ** (intercept + slope * log_freqs)

            # Black dashed line, no legend
            plt.plot(freqs_fit, fitted_power * offset_mult, '--', color='black', lw=1.2)

        # Save to Excel
        df = pd.DataFrame({
            "Frequency (THz)": freqs_thz,
            "Power": power,
            "Offset Power": offset_power
        })
        df.to_excel(writer, sheet_name=label[:31], index=False)

    writer.close()

    plt.xlabel("Frequency [THz] (log-scale)", fontweight='bold')
    plt.ylabel("Power Spectral Density", fontweight='bold')

    # Remove y-axis tick marks
    plt.gca().yaxis.set_ticks([])

    plt.legend(frameon=False)
    plt.grid(False, which='both')
    plt.tight_layout()
    plt.savefig(output_png, dpi=300)
    plt.show()

# === MAIN ===
if __name__ == "__main__":
    xvg_files = [
        "static_no_shear.xvg",
        "1s_shear_rate.xvg",
        "10s_shear_rate.xvg",
        "100s_shear_rate.xvg"
    ]
    labels = [
        "static condition",
        "1 s$^{-1}$ shear rate",
        "10 s$^{-1}$ shear rate",
        "100 s$^{-1}$ shear rate"
    ]

    spectra = []
    for file in xvg_files:
        time_fs, distance = read_xvg(file)
        freqs_thz, power = fourier_analysis(distance, time_fs)
        spectra.append((freqs_thz, power))

    plot_log_log_fourier(spectra, labels=labels,
                         excel_file="fft_tune.xlsx",
                         offset_factor=1e3,
                         fit_min=0.2,
                         output_png="PSD_tune.png")
