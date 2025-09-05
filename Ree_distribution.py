import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import gaussian_kde

# === Set global font styles ===
plt.rcParams.update({
    'font.family': 'Arial',
    'font.size': 12,
    'axes.titlesize': 14,
    'axes.labelsize': 13,
    'xtick.labelsize': 11,
    'ytick.labelsize': 11,
    'legend.fontsize': 12
})

def read_xvg(filename):
    """Extracts the end-to-end distances from an .xvg file."""
    distances = []
    with open(filename, 'r') as file:
        for line in file:
            if line.startswith(('@', '#')):
                continue
            parts = line.strip().split()
            if len(parts) >= 2:
                distances.append(float(parts[1]))  # Second column is distance
    return np.array(distances)

def smooth_kde(data, num_points=200):
    """Applies Gaussian KDE and returns X, Y (smoothed) and peak (mode) location."""
    kde = gaussian_kde(data)
    x_vals = np.linspace(0, max(data), num_points)  # Start from x = 0
    y_vals = kde(x_vals)
    peak_idx = np.argmax(y_vals)
    peak_val = x_vals[peak_idx]
    return x_vals, y_vals, peak_val

def plot_distributions_with_peaks(xvg_files, labels, output_excel='d_distributions.xlsx'):
    plt.figure(figsize=(5, 4))
    writer = pd.ExcelWriter(output_excel, engine='openpyxl')

    # Predefined color palette
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']  # blue, orange, green, red

    for i, (file, label) in enumerate(zip(xvg_files, labels)):
        distances = read_xvg(file)
        x_vals, y_vals, peak_val = smooth_kde(distances)
        mean_val = np.mean(distances)

        color = colors[i % len(colors)]

        # Plot KDE curve
        plt.plot(x_vals, y_vals, label=label, color=color, linewidth=2)
        # Plot vertical line at peak with half linewidth
        plt.axvline(peak_val, color=color, linestyle='--', linewidth=1)

        # Save to Excel
        df = pd.DataFrame({
            'Distance (nm)': x_vals,
            'Probability Density': y_vals
        })
        df.loc[0, 'Peak Distance (nm)'] = peak_val
        df.loc[0, 'Mean Distance (nm)'] = mean_val
        df.to_excel(writer, sheet_name=label[:31], index=False)

    writer.close()

    # Finalize plot
    # plt.title("Distribution of End-to-End Distances", fontweight='bold')  # Removed
    plt.xlabel("End-to-End Distance (nm)", fontweight='bold')
    plt.ylabel("Probability Density", fontweight='bold')
    plt.ylim(bottom=0)  # Start y-axis from 0
    plt.xlim(left=0)
    plt.legend(frameon=False)  # Remove legend frame
    plt.tight_layout()
    plt.savefig('End_to_end_distributions.png', dpi=300)
    plt.show()

# === Example Usage ===
xvg_files = ['static_no_shear.xvg', '1s_shear_rate.xvg', '10s_shear_rate.xvg', '100s_shear_rate.xvg']
labels = ['static condition', '1s(-1) shear rate', '10s(-1) shear rate', '100s(-1) shear rate']

plot_distributions_with_peaks(xvg_files, labels)
