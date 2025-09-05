import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import linregress
import pandas as pd

# === Set global font and plot style ===
plt.rcParams.update({
    'font.family': 'Arial',
    'font.size': 12,
    'axes.labelsize': 13,
    'axes.titlesize': 14,
    'xtick.labelsize': 11,
    'ytick.labelsize': 11,
    'axes.titleweight': 'bold',
    'text.color': 'black',
    'axes.labelcolor': 'black',
    'xtick.color': 'black',
    'ytick.color': 'black',
    'legend.fontsize': 11
})

# === Load GROMACS .xvg MSD file ===
def load_xvg(filename):
    data = []
    with open(filename) as f:
        for line in f:
            if line.startswith(('@', '#')):
                continue
            data.append([float(x) for x in line.strip().split()])
    return np.array(data)

# === File paths ===
xvg_file = "WAT_100s.xvg"
excel_out = "anomalous_diffusion_analysis_WAT_100s.xlsx"
plot_out_loglog = "alpha_WAT_100s.png"
plot_out_msd = "msd_WAT_100s.png"

# === Load data ===
data = load_xvg(xvg_file)
time = data[:, 0]  # ps
msd = data[:, 1]   # nm²

# === Filter for log-log fit: time ≥ 100 ps
valid = (time >= 100) & (msd > 0)
log_time = np.log10(time[valid])
log_msd = np.log10(msd[valid])

# === Linear regression in log-log space (α)
slope, intercept, r_value, p_value, std_err = linregress(log_time, log_msd)
alpha = slope
fit_log_msd = slope * log_time + intercept  # Not used in plot (per request)

# === Plot 1: Alpha raw log-log data only (custom ticks at 0.5 intervals)
plt.figure(figsize=(3, 3))
plt.plot(log_time, log_msd, 'o', markersize=4, markeredgewidth=0.2, markerfacecolor='none', color='black')
plt.xlabel('log(Time)', fontweight='bold', labelpad=10, fontsize=14)
plt.ylabel('log(MSD)', fontweight='bold', labelpad=10, fontsize=14)

#plt.figure(figsize=(3, 3))
#plt.plot(
#    log_time, log_msd,
#    marker='o',
#    linestyle='None',
#    markersize=3,
#    markeredgewidth=0.5,
#    markeredgecolor='grey',
#   markerfacecolor='none'
#)
# Set x-axis ticks at 0.5 intervals
x_min = np.floor(min(log_time) * 2) / 2
x_max = np.ceil(max(log_time) * 2) / 2
xticks = np.arange(x_min, x_max + 0.01, 0.5)
plt.xticks(xticks)

# Let y-ticks be automatic (but visible)
plt.grid(False)
plt.tight_layout()
plt.savefig(plot_out_loglog, dpi=300)
plt.close()

# === Plot 2: MSD vs Time
plt.figure(figsize=(5.5, 4))
plt.plot(time, msd, color='#d62728', linewidth=3.5)
plt.xlabel('Time [ps]', fontweight='bold', labelpad=10)
plt.ylabel('MSD [nm²]', fontweight='bold', labelpad=10)
plt.xlim(left=0)
plt.ylim(0, 4000)
plt.grid(False)
plt.tight_layout()
plt.savefig(plot_out_msd, dpi=300)
plt.close()

# === Save data to Excel
df_raw = pd.DataFrame({
    'Time_ps': time,
    'MSD_nm2': msd
})
df_log = pd.DataFrame({
    'log10_Time_ps': log_time,
    'log10_MSD_nm2': log_msd,
    'Fit_log10_MSD': fit_log_msd
})
with pd.ExcelWriter(excel_out) as writer:
    df_raw.to_excel(writer, sheet_name="Raw_MSD", index=False)
    df_log.to_excel(writer, sheet_name="LogLog_Fit_t≥100ps", index=False)

# === Output summary
print(f"\n✅ Anomalous exponent α = {alpha:.4f}")
print(f"✅ Saved alpha plot (raw log-log, no fit): {plot_out_loglog}")
print(f"✅ Saved MSD vs Time plot: {plot_out_msd}")
print(f"✅ Data saved to Excel: {excel_out}")
