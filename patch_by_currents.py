import efel
import pyabf
import numpy as np
import glob
import pandas as pd
import os

df0 = pd.DataFrame()
df20 = pd.DataFrame()
df40 = pd.DataFrame()
df60 = pd.DataFrame()
df80 = pd.DataFrame()
df100 = pd.DataFrame()
df120 = pd.DataFrame()
df140 = pd.DataFrame()
df160 = pd.DataFrame()
df180 = pd.DataFrame()
df200 = pd.DataFrame()


df_list = [df0, df20, df40, df60, df80, df100, df120, df140, df160, df180, df200]

results_df = pd.DataFrame()
rate_df = pd.DataFrame()
ap_df = pd.DataFrame()

efel.api.set_threshold(0)

file_list = glob.glob("path/to/*.abf")


for file in file_list:
    print(file)
    rate_tot = np.array([])
    ap_tot = np.array([])
    ir_tot = np.array([])
    cap_tot = np.array([])
    
    rheobase = None
    rmp = None
    
    abf = pyabf.ABF(file)
    abf.setSweep(0)
    stim_start = np.where(abf.sweepC != 0)[0][0]/10
    stim_end = np.where(abf.sweepC != 0)[0][-1]/10
    
    for i in range(0, 21):
        abf.setSweep(i)
        if i == 10:
            current = 0
        else:
            current = abf.sweepC[abf.sweepC != 0][0]
        
        trace = {'T': abf.sweepX*1000, 
                 'V': abf.sweepY,
                 'stim_start': [stim_start],
                 'stim_end': [stim_end]} 
        
        
        feature_values = efel.get_feature_values([trace], ['peak_time','AP_begin_indices','voltage_base',
                                                           'steady_state_voltage_stimend','decay_time_constant_after_stim',
                                                           'AP_height','AHP_depth'])[0]
         
        if i in [6, 7, 8, 9]:
            voltage_deflection = feature_values['steady_state_voltage_stimend'][0]-feature_values['voltage_base'][0]
            input_resistance = voltage_deflection/current
            ir_tot = np.append(ir_tot, input_resistance)
            capacitance = feature_values['decay_time_constant_after_stim'][0]/input_resistance
            cap_tot = np.append(cap_tot, capacitance)
        
        if i > 9 and rheobase is None and feature_values['peak_time'] is not None:
            rheobase = current  
        
        if feature_values['peak_time'] is not None and len(feature_values['peak_time'])>1:
            isi = np.mean(np.diff(feature_values['peak_time']))
            rate_tot = np.append(rate_tot, 1/isi)
            
            ap = len(feature_values['peak_time'])
            ap_tot = np.append(ap_tot, ap)
        else:
            rate_tot = np.append(rate_tot, 0)
            ap_tot = np.append(ap_tot, 0)
        
        df_idx = i - 10
        basename = os.path.basename(file)[:-4]
        if i > 9 and feature_values['AP_begin_indices'] is not None and len(feature_values['AP_begin_indices'])>0:
            
            time = abf.sweepX*1000  
            voltage = abf.sweepY  


            rmp = feature_values['voltage_base'][0]
            latency = feature_values['AP_begin_indices'][0] - np.where(abf.sweepC != 0)[0][0]
            threshold = abf.sweepY[feature_values['AP_begin_indices'][0]]
            isi_av = np.mean(np.diff(feature_values['peak_time']))
            ap_amp = np.mean(feature_values.get('AP_height', [0])) 
            
            v10 = 0.1 * feature_values['AP_height'][0]
            v90 = 0.9 * feature_values['AP_height'][0]
            
            idx_10_rise = np.where((abf.sweepY >= v10) & (abf.sweepX * 1000 <= feature_values['peak_time'][0]))[0][0]
            idx_90_rise = np.where((abf.sweepY >= v90) & (abf.sweepX * 1000 <= feature_values['peak_time'][0]))[0][0]
            rise_time = (idx_90_rise - idx_10_rise)/10
            
  
            idx_10_decay = np.where((abf.sweepY <= v10) & (abf.sweepX * 1000 >= feature_values['peak_time'][0]))[0][0]
            idx_90_decay = np.where((abf.sweepY <= v90) & (abf.sweepX * 1000 >= feature_values['peak_time'][0]))[0][0]
            decay_time = (idx_10_decay - idx_90_decay)/10
            
            half_amplitude = feature_values['AP_height'][0] / 2

            peak_idx = round(feature_values['peak_time'][0]*10)

            left_crossing = np.where(abf.sweepY[:peak_idx] >= half_amplitude)[0][0]
            right_crossing = np.where(abf.sweepY[peak_idx:] <= half_amplitude)[0][0]
            
            left_time = abf.sweepX[left_crossing]
            right_time = abf.sweepX[peak_idx + right_crossing]  
            
            half_width = (right_time - left_time)*1000
            
            fahp = feature_values['AHP_depth'][0]
            
            
            df_list[df_idx][f"{basename}"] = [rmp, latency, threshold, isi_av, ap_amp, 
                                    rise_time, decay_time, half_width, fahp]

        else:
                       
            df_list[df_idx][f"{basename}"] = ["NA", "NA", "NA", "NA", "NA", 
                                    "NA", "NA", "NA", "NA"]
            
    results_df[basename] = [np.mean(ir_tot), np.mean(cap_tot), rheobase]
    results_df.index = ['input_resistance','capacitance','rheobase']
    rate_df[basename] = rate_tot
    ap_df[basename] = ap_tot
    
currents = range(0, 201, 20)

output_path = os.path.join(os.path.dirname(file), 'extracted_features.xlsx')

with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
    for idx, df in enumerate(df_list):
        df.index = ['rmp', 'latency', 'threshold', 'isi_av', 'ap_amp',
                    'rise_time', 'decay_time', 'half_width', 'fahp']
        current = currents[idx]
        df.to_excel(writer, sheet_name=f'Current_{current}pA')
    
    results_df.to_excel(writer, sheet_name='Results')
    rate_df.to_excel(writer, sheet_name='Firing_Rate')
    ap_df.to_excel(writer, sheet_name='AP_Counts')
    
mean_df = df_list[0].copy()
mean_df[:] = 0
count_df = df_list[0].copy()
count_df[:] = 0

for df in df_list:
    df_numeric = df.replace("NA", np.nan).astype(float)
    is_valid = df_numeric.notna()

    mean_df += df_numeric.fillna(0)
    count_df += is_valid.astype(int)

average_df = mean_df / count_df
results_df = results_df[average_df.columns]
final_df = pd.concat([average_df, results_df])
final_df.to_excel(os.path.join(os.path.dirname(file), 'average_across_currents.xlsx'))