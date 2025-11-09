#%%
import matplotlib.pyplot as plt
from KeithleyInstruments import PM6485
import numpy as np
#%% Connect to the Keithley 6485
pm = PM6485(port='COM14')

#%% 
#%time pm.buffer(count=30, buffer_delay=0, buffer_itime=20e3)


#%% Create a buffer reading
time, values = pm.buffer(count=100, buffer_delay=0.1, buffer_itime=20e-3)
plt.plot(time, values, '-o')
plt.xlabel('Time $t$ in s')
plt.ylabel('Current $I$ in A')
#plt.ylim(1e-6, 10e-6)
mean = np.mean(values)
std = np.std(values)
plt.hlines(mean, 0, 18)
plt.hlines(mean+std, 0, 18)
plt.hlines(mean-std, 0, 18)

plt.show()


#%% 
#%time pm.getMeanValue(count=5, buffer_delay=0, buffer_itime=5)

#%% Create a mean reading
mean_value = pm.getMeanValue(count=10, buffer_delay=20e3, buffer_itime=10e3)
print(mean_value)


#%% Disconnect from the Keithley 6485
pm.close()
# %%
