import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd

# ---------------------------------------------------------
# The Hague 2025
# ---------------------------------------------------------
np.random.seed(105) # Kept identical so you can compare the new yield logic

dates = pd.date_range(start='2025-01-01', end='2025-12-31', freq='14D')
months = dates.month

climate_logs = {
    1:  {'t': 4.0,  'r': 32},
    2:  {'t': 3.8,  'r': 24}, 
    3:  {'t': 6.2,  'r': 25},
    4:  {'t': 9.0,  'r': 18}, 
    5:  {'t': 12.5, 'r': 26},
    6:  {'t': 15.2, 'r': 30},
    7:  {'t': 17.5, 'r': 38},
    8:  {'t': 17.5, 'r': 42}, 
    9:  {'t': 14.8, 'r': 40},
    10: {'t': 11.0, 'r': 45}, 
    11: {'t': 7.5,  'r': 42},
    12: {'t': 4.5,  'r': 38}
}

temp_c = np.zeros(len(dates))
rainfall_mm = np.zeros(len(dates))
soil_moisture_pct = np.zeros(len(dates))
soil_ph = np.zeros(len(dates))
baseline_ph = 6.6 

for i, date in enumerate(dates):
    m = date.month
    
    temp_c[i] = np.random.normal(climate_logs[m]['t'], 3.5)
    
    scale_factor = climate_logs[m]['r'] / 1.5 
    rainfall_mm[i] = np.random.gamma(shape=1.5, scale=scale_factor)
    
    if i == 0:
        soil_moisture_pct[i] = 60.0 + (rainfall_mm[i] * 0.5) - (temp_c[i] * 0.2)
        soil_ph[i] = baseline_ph - (rainfall_mm[i] * 0.003)
    else:
        evaporation = temp_c[i] * 0.6
        soil_moisture_pct[i] = (0.6 * soil_moisture_pct[i-1]) + (rainfall_mm[i] * 0.9) - evaporation + np.random.normal(0, 5.0)
        soil_ph[i] = (0.4 * soil_ph[i-1]) + (0.6 * baseline_ph) - (rainfall_mm[i] * 0.003) + np.random.normal(0, 0.03)

soil_moisture_pct = np.clip(soil_moisture_pct, 15, 95)
temp_c = np.round(temp_c, 1)
rainfall_mm = np.round(rainfall_mm, 1)
soil_moisture_pct = np.round(soil_moisture_pct, 1)
soil_ph = np.round(soil_ph, 2)

# ---------------------------------------------------------
# 2. Calculate Harvest Yield
# ---------------------------------------------------------

harvest_raw = (rainfall_mm / 15.0) + ((soil_moisture_pct - 60.0) / 15.0) - 1.0
harvest_yield = np.clip(np.round(harvest_raw), 0, 4).astype(int)

# ---------------------------------------------------------
# 3. Set up the figure aesthetics
# ---------------------------------------------------------
fig, ax1 = plt.subplots(figsize=(15, 8))
fig.patch.set_facecolor('white')
ax1.set_facecolor('white')
ax1.spines['top'].set_visible(False)

# ---------------------------------------------------------
# 4. Plot Primary Axis (Rain, Temp, Soil Moisture)
# ---------------------------------------------------------
ax1.bar(dates, rainfall_mm, color='#B0D4E3', alpha=0.7, label='Rainfall Accumulation (mm)', width=10)
ax1.plot(dates, temp_c, color='#333333', linewidth=2, marker='o', markersize=5, label='Mean Temp (°C)')
ax1.plot(dates, soil_moisture_pct, color='#2A9D8F', linewidth=2, marker='s', markersize=5, label='Soil Moisture (%)')

ax1.set_xlabel('Collection Date (Bi-weekly)', fontsize=12, fontweight='bold', labelpad=10)
ax1.set_ylabel('Temp (°C) / Moisture (%) / Rain (mm)', fontsize=12, fontweight='bold', labelpad=10)
ax1.tick_params(axis='y', labelcolor='#333333')

ax1.xaxis.set_major_locator(mdates.MonthLocator())
ax1.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
plt.xticks(rotation=45, ha='right')

# ---------------------------------------------------------
# 5. Create Secondary Axis (Soil pH)
# ---------------------------------------------------------
ax2 = ax1.twinx()
ax2.spines['top'].set_visible(False)
ax2.plot(dates, soil_ph, color='#E76F51', linewidth=2, linestyle='--', marker='^', markersize=6, label='Topsoil pH')
ax2.set_ylabel('Soil pH', fontsize=12, fontweight='bold', color='#E76F51', rotation=270, labelpad=20)
ax2.tick_params(axis='y', labelcolor='#E76F51')
ax2.set_ylim(6.0, 6.8) 

# ---------------------------------------------------------
# 6. Create Tertiary Axis (Harvest Yield)
# ---------------------------------------------------------
ax3 = ax1.twinx()
ax3.spines['top'].set_visible(False)
ax3.spines['right'].set_position(('outward', 60)) 
ax3.plot(dates, harvest_yield, color='#8AB17D', linewidth=2, linestyle=':', marker='*', markersize=12, label='Harvest Yield (Units)')
ax3.set_ylabel('Harvest Yield (0-4)', fontsize=12, fontweight='bold', color='#8AB17D', rotation=270, labelpad=20)
ax3.tick_params(axis='y', labelcolor='#8AB17D')
ax3.set_ylim(-0.5, 4.5)
ax3.yaxis.set_major_locator(ticker.MultipleLocator(1))

# ---------------------------------------------------------
# 7. Formatting and Legends
# ---------------------------------------------------------
plt.title('Mesocosm Log: Yield & Environmental Interactions (The Hague, 2025)', fontsize=14, fontweight='bold', pad=20)

lines_1, labels_1 = ax1.get_legend_handles_labels()
lines_2, labels_2 = ax2.get_legend_handles_labels()
lines_3, labels_3 = ax3.get_legend_handles_labels()

ax1.legend(lines_1 + lines_2 + lines_3, labels_1 + labels_2 + labels_3, 
           loc='upper center', bbox_to_anchor=(0.5, -0.15), frameon=False, ncol=3)

plt.subplots_adjust(bottom=0.25, right=0.85)

# ---------------------------------------------------------
# 8. Save as SVG and Show Graph
# ---------------------------------------------------------
plt.savefig('hague_mesocosm_2025_strict.svg', format='svg', bbox_inches='tight')
plt.show()