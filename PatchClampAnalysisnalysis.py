import pyabf
import numpy as np
import pandas as pd
import glob

file_list = glob.glob("path/to/*.abf")
    
V_thr_tot = []
ap_height_tot = []
hw_tot = []
rise_time_tot = []
decay_time_tot = []
ahp_tot = []
ir_tot = []
cap_tot= []
latency_tot = []
    
sweep = 16
    
for file in file_list:    
    abf = pyabf.ABF(file)
    abf.setSweep(sweep)
    df = pd.DataFrame()
    df['time'] = abf.sweepX*1000
    df['voltage'] = abf.sweepY
    df['diff'] = np.append(abf.sweepY[0],np.diff(abf.sweepY))
    
    stim_start = np.where(abf.sweepC != 0)[0][0]*0.1
    stim_end = np.where(abf.sweepC != 0)[0][-1]*0.1

    start_search = stim_start*10+5
    thr_cand = np.where((df['diff']>1) & (df['time']>start_search*0.1))[0]
    if len(thr_cand)>1:
        thr_idx = np.where(np.diff(thr_cand)==1)[0][0]
    else:
        thr_idx=0
        
    idx_thr = np.where((df['diff']>1) & (df['time']>start_search*0.1))[0][0]
    
    latency = idx_thr*0.1 - stim_start
    latency_tot.append(latency)
    
    V_thr = df.loc[idx_thr, 'voltage']
    V_thr_tot.append(V_thr)
    
    idx_peak = np.where((df['diff']<0) & (df['time']>idx_thr/10))[0][0]
    
    V_peak = df.loc[idx_peak, 'voltage']
    
    ap_height = abs(V_peak - V_thr)
    ap_height_tot.append(ap_height)
    
    idx_50_rise = np.where((df['voltage']>V_thr+ap_height*0.5) & (df['time']>idx_thr*0.1))[0][0]
    idx_50_fall = np.where((df['voltage']>V_thr+ap_height*0.5) & (df['time']>idx_peak*0.1))[0][0]
       
    hw = (idx_50_fall - idx_50_rise)*0.05
    hw_tot.append(hw)
    
    idx_10_rise = np.where((df['voltage']>V_thr+ap_height*0.1) & (df['time']>idx_thr*0.1))[0][0]
    idx_90_rise = np.where((df['voltage']>V_thr+ap_height*0.9) & (df['time']>idx_thr*0.1))[0][0]
    
    rise_time = (idx_90_rise - idx_10_rise)*0.1
    rise_time_tot.append(rise_time)
    
    idx_10_fall = np.where((df['voltage']<V_thr+ap_height*0.1) & (df['time']>idx_peak*0.1))[0][0]
    idx_90_fall = np.where((df['voltage']<V_thr+ap_height*0.9) & (df['time']>idx_peak*0.1))[0][0]
    
    decay_time = (idx_10_fall - idx_90_fall)*0.1
    decay_time_tot.append(decay_time)
    
    
    aph_cand = np.where((df['diff']>0) & (df['time']>idx_peak*0.1))[0]
    aph_idx = np.where(np.diff(aph_cand)==1)[0][0]
    idx_ahp = np.where((df['diff']>0) & (df['time']>idx_peak*0.1))[0][aph_idx]
    
    ahp = df.loc[idx_ahp, 'voltage'] - V_thr
    ahp_tot.append(ahp)
        

import pandas as pd


df = pd.DataFrame([latency_tot,
                   V_thr_tot,
                   ap_height_tot,
                   rise_time_tot,
                   decay_time_tot,
                   hw_tot,
                   ahp_tot])

df.to_csv('compiled_data.csv', index=False)    

