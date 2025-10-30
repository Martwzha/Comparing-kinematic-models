# -*- coding: utf-8 -*-
"""
Purpose:     
Author: Martin Zhang
Date created: Tue Sep 30 14:14:58 2025

"""

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import spm1d

participants = ('P15', 'P14', 'P13', 'P12', 'P11', 'P10', 'P09', 'P08', 'P07', 'P06', 'P05', 'P04', 'P03', 'P02')
# participants = ('P03',)
sessions = ('1', '2')
# perts = ('8AR',)
perts = ('10L',)
replicates = ('01', '02', '03')
models = ('', '__CGM2')


outcomes = ['Left Hip Sagittal', 'Left Hip Coronal', 'Left Hip Transverse', 
      'Right Hip Sagittal', 'Right Hip Coronal', 'Right Hip Transverse', 
      'Left Knee Sagittal', 'Left Knee Coronal', 'Left Knee Transverse', 
      'Right Knee Sagittal', 'Right Knee Coronal', 'Right Knee Transverse', 
      'Left Ankle Sagittal', 'Left Ankle Coronal', 'Left Ankle Transverse', 
      'Right Ankle Sagittal', 'Right Ankle Coronal', 'Right Ankle Transverse', 
      'TrnkSag', 'TrnkCor', 'TrnkTra', 
      'Mediolateral CoM', 'Anteroposterior CoM', 
      'Mediolateral XCoM', 'Anteroposterior XCoM', 
      # dynamic stability
      'Anterior MoS', 'PosMosMin', 'Mediolateral MoS']


count = len(participants) * len(sessions) * len(perts) * len(replicates) * len(models)


configs = [(participant, session, pert, replicate, model) \
            for participant in participants \
            for session in sessions \
            for pert in perts \
            for replicate in replicates \
            for model in models]
    

data = np.zeros((len(models), len(sessions), len(participants), len(perts), len(replicates), len(outcomes), 101))


# populate the data array
for participant, session, pert, replicate, model in configs:
    # read in the data
    filepath = '../PERT OUTPUTS/' \
        + '_'.join((participant, session, pert, replicate, model)) + '.txt'
    try:
        values = np.loadtxt(filepath)
    except FileNotFoundError:
        print(filepath, 'doesn\'t exist!')
        continue 
    
    # allocate into array
    for i, row in enumerate(values):
        if i < 21:
            data[models.index(model),
                 sessions.index(session), 
                 participants.index(participant), 
                 perts.index(pert),
                 replicates.index(replicate),
                 i, :] = row 
        elif i > 22:
            data[models.index(model),
                 sessions.index(session), 
                 participants.index(participant), 
                 perts.index(pert),
                 replicates.index(replicate),
                 i - 2, :] = row 
        


# %% intermodel SPM 

# PiG is data[0,:,:,:,:,:]
# CGM2 is data[1,:,:,:,:,:] 

with PdfPages('../Plots/' + perts[0] + ' Intermodel SPM.pdf') as pdf:
    for i in range(len(outcomes)):
        
        t  = spm1d.stats.ttest_paired(
            data[0,:,:,:,:,i,:].reshape((-1,101)), 
            data[1,:,:,:,:,i,:] .reshape((-1,101))
            )
        ti = t.inference(alpha=0.05, two_tailed=True)
        
        plt.figure( figsize=(8, 4) )
        ax     = plt.axes( (0.1, 0.15, 0.35, 0.7) )
        spm1d.plot.plot_mean_sd(data[0,:,:,:,:,i,:].reshape((-1,101)))
        spm1d.plot.plot_mean_sd(data[1,:,:,:,:,i,:].reshape((-1,101)), linecolor='r', facecolor='r')
        ax.axhline(y=0, color='k', linestyle=':')
        ax.set_xlabel('Time (%)')
        # ax.set_ylabel('Angle (°)')
        ax.set_ylabel('Position (m)')
        # ax.set_ylabel('Distance (m)')
        
        ax     = plt.axes((0.55,0.15,0.35,0.7))
        ti.plot()
        ti.plot_threshold_label(fontsize=8)
        ti.plot_p_values(size=10, offsets=[(0,0.3)])
        ax.set_xlabel('Time (%)')
        
        plt.suptitle(outcomes[i], y=0.93)
        
        pdf.savefig()
        plt.show()
        plt.close()
        

