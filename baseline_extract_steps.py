# -*- coding: utf-8 -*-
"""
Purpose:     
Author: Martin Zhang
Date created: Thu Sep 18 17:44:16 2025

"""

import btk
import csv
import glob

import processing as pro


participants = ('P10', 'P12'); belt_speed = 1.3
# participants = ('P05', 'P08', 'P13'); belt_speed = 1.1
# participants = ('P01', 'P02', 'P03', 'P04', 'P06', 'P07', 'P09', 'P11', 'P14', 'P15'); belt_speed = 1.2
sessions = ('S1', 'S2')
models = ('', '__CGM2')
check = False    # whether to show plot and dialogue box 

configs = [(participant, session, model) for participant in participants \
           for session in sessions for model in models]
    
    
reader = btk.btkAcquisitionFileReader()

for participant_no, session_no, model in configs: 
    
    # retrieve static file for leg length 
    static_filename = glob.glob('../C3D EXPORT/' + participant_no \
                         + '/' + session_no + '/STATIC.c3d')[0]
    reader.SetFilename(static_filename)
    reader.Update()
    acq = reader.GetOutput() 
    
    # calc leg length 
    static_LASI = - acq.GetPoint("LASI").GetValues() / 1000
    static_RASI = - acq.GetPoint("RASI").GetValues() / 1000
    static_LANK = - acq.GetPoint("LANK").GetValues() / 1000
    static_RANK = - acq.GetPoint("RANK").GetValues() / 1000
    leg_length = pro.scaled_leg_length(static_LASI, static_RASI, 
                                       static_LANK, static_RANK)
    
    # find the baseline for this trial 
    filepath = glob.glob('../C3D EXPORT/' + participant_no \
                         + '/' + session_no + '/BASELINE.c3d')[0]
    reader.SetFilename(filepath)
    reader.Update()
    acq = reader.GetOutput()
    
    
    # get kinematic data
    angles = (acq.GetPoint("LHipAngles" + model).GetValues().transpose(),
                acq.GetPoint("RHipAngles" + model).GetValues().transpose(),
                acq.GetPoint("LKneeAngles" + model).GetValues().transpose(),
                acq.GetPoint("RKneeAngles" + model).GetValues().transpose(),
                acq.GetPoint("LAnkleAngles" + model).GetValues().transpose(),
                acq.GetPoint("RAnkleAngles" + model).GetValues().transpose(),
                acq.GetPoint("RThoraxAngles" + model).GetValues().transpose() \
                    if model == '' \
                    else - acq.GetPoint("RThoraxAngles" + model).GetValues().transpose()
                )
    # get ML CoM, AP CoM, ML XCoM, AP XCoM, ant MoS, post MoS, ML MoS 
    stability_measures = pro.MoS_visual(acq, model, leg_length, 
                                        filepath, belt_speed=belt_speed, check=check)
    
    
    # segment into individual gait cycles
    steps, counters, counter_offs = pro.segment_baseline(acq)
    
    for i, step in enumerate(steps):
        with open("D:/Honours data TEST/BASELINES/" + participant_no + "_" \
                  + session_no + "_" + str(i) + model + '.txt', 'w') as file:
            # make tab-spaced delimiter
            writer = csv.writer(file, delimiter='\t')
            
            # starting and ending index
            start, end = step
            
            # normalise data to 101 points and write to file 
            for angle in angles:
                for dimension in range(len(angle)):
                    writer.writerow(pro.normalise(angle[dimension, start:end], None))
            
            writer.writerow([counters[i]] * 101)
            writer.writerow([counter_offs[i]] * 101)
            
            for j, measure in enumerate(stability_measures):
                if j == 0:
                    writer.writerow(pro.normalise(measure.transpose()[start:end], 
                                                  'CoM', leg_length, 'ML'))
                elif j == 1:
                    writer.writerow(pro.normalise(measure.transpose()[start:end], 
                                                  'CoM', leg_length, 'AP'))
                elif j == 2:
                    writer.writerow(pro.normalise(measure.transpose()[start:end], 
                                                  'XCoM', leg_length, 'AP'))
                elif j == 3:
                    writer.writerow(pro.normalise(measure.transpose()[start:end], 
                                                  'XCoM', leg_length, 'ML'))
                elif j in (4, 5):
                    writer.writerow(pro.normalise(measure.transpose()[start:end], 
                                                  'MoS', leg_length, 'AP'))
                else:
                    writer.writerow(pro.normalise(measure.transpose()[start:end], 
                                                  'MoS', leg_length, 'ML'))