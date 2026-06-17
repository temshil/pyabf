import pyabf
import matplotlib.pyplot as plt

abf = pyabf.ABF("path/to/.abf")  
abf.setSweep(1)  
abf.sweepY      
abf.sweepX       
abf.sweepC      

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6))
 
voltage_channel = 0
current_channel = 0



for sweep in abf.sweepList:
    abf.setSweep(sweep, voltage_channel)
    ax1.plot(abf.sweepX, abf.sweepY)
    ax1.set_ylabel(abf.sweepLabelY)
 
    abf.setSweep(sweep, channel=current_channel)
    ax2.plot(abf.sweepX, abf.sweepC)
    ax2.set_ylabel(abf.sweepLabelC)
 

plt.show()