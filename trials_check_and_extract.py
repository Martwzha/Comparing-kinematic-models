# -*- coding: utf-8 -*-
"""
Purpose:     
Author: Martin Zhang
Date created: Sat Aug 23 19:01:09 2025

"""

import btk
import csv
import glob
import numpy as np
import re

import processing as pro



# participant_nos = ('15', '14', '11', '09', '07', '06', '04', '03', '02'); belt_speed = 1.2
# participant_nos = ('13', '08', '05'); belt_speed = 1.1
participant_nos = ('12', '10'); belt_speed = 1.3
session_nos = ('1', '2')              # session number 
check = False

filename = 0        # 0 if scanning all files, otherwise state file name 


reader = btk.btkAcquisitionFileReader()

for participant_no in participant_nos:
    for session_no in session_nos:
        

        trial_filenames = glob.glob("../C3D EXPORT/P" + participant_no \
                                    + "/S" + session_no + "/*.c3d") \
                            if not filename \
                            else ["../C3D EXPORT/P" + participant_no \
                                  + "/S" + session_no + "/" + filename]
        
        static_filenames = glob.glob("../C3D EXPORT/P" + participant_no \
                                    + "/S" + session_no + "/STATIC*.c3d")
        
        for static in static_filenames:
            if static in trial_filenames:
                trial_filenames.remove(static)
        static_filename = static_filenames[-1]
        

        
        
        
        # %% determine leg length 
        reader.SetFilename(static_filename)
        reader.Update()
        acq = reader.GetOutput() 
        
        static_LASI = - acq.GetPoint("LASI").GetValues() / 1000
        static_RASI = - acq.GetPoint("RASI").GetValues() / 1000
        static_LANK = - acq.GetPoint("LANK").GetValues() / 1000
        static_RANK = - acq.GetPoint("RANK").GetValues() / 1000
        leg_length = pro.scaled_leg_length(static_LASI, static_RASI, 
                                           static_LANK, static_RANK)
        
        
        
        
        # %% process dynamics 
        step_lengths = []
        step_widths = []
        step_times = []
        names = []
        
        # loop through all the files 
        for trial_filename in trial_filenames:
            trial_name = trial_filename.split('/')[-1].split('\\')[-1][:-4]
            # get acquisition 
            reader.SetFilename(trial_filename)
            reader.Update()
            acq = reader.GetOutput()
            metadata = acq.GetMetaData()
            
            
            models = ('PiG', 'CGM2')
            tails = ('', '__CGM2')
            for i in range(2):
                
                # obtain MoS-related parameters
                stability_measures = list(
                    pro.MoS_visual(acq, models[i], leg_length, trial_name, 
                                   belt_speed=belt_speed, check=check))
                
                # if not approved, break out of the loop 
                if type(stability_measures[0]).__name__ == 'NoneType':
                    continue 
                
                
                
                # get the foot on and pert events 
                l_heel_strike, r_heel_strike, l_toe_off, r_toe_off, pert, _ = pro.get_events(acq)
                # extract the time period of the first gait cycle post-perturbation 
                start, end = pro.recovery_step_interval(pert, 
                                                        l_heel_strike, 
                                                        r_heel_strike)
                
                
                # get remaining steps
                left_rem = l_heel_strike[pert:]
                right_rem = r_heel_strike[pert:]
                
                if l_heel_strike[start]:
                    counter = np.argmax(right_rem) + pert - start
                    counter = counter / (end - start)
                    
                    if np.argmax(l_toe_off[pert:]) <= np.argmax(right_rem):
                        counter_off = counter 
                    else:
                        counter_off = np.argmax(l_toe_off[pert:]) + pert - start 
                        counter_off = counter_off / (end - start)
                        
                elif r_heel_strike[start]:
                    counter = np.argmax(left_rem) + pert - start
                    counter = counter / (end - start)
                    
                    if np.argmax(r_toe_off[pert:]) <= np.argmax(left_rem):
                        counter_off = counter 
                    else:
                        counter_off = np.argmax(r_toe_off[pert:]) + pert - start 
                        counter_off = counter_off / (end - start)
                else:
                    print('huh?')
                    counter = None
                    counter_off = None
                   
                    
                    
                
                
                # %%% extract outcomes 
                angles = [acq.GetPoint("LHipAngles" + tails[i]).GetValues().transpose(),
                            acq.GetPoint("RHipAngles" + tails[i]).GetValues().transpose(),
                            acq.GetPoint("LKneeAngles" + tails[i]).GetValues().transpose(),
                            acq.GetPoint("RKneeAngles" + tails[i]).GetValues().transpose(),
                            acq.GetPoint("LAnkleAngles" + tails[i]).GetValues().transpose(),
                            acq.GetPoint("RAnkleAngles" + tails[i]).GetValues().transpose(),
                            acq.GetPoint("RThoraxAngles" + tails[i]).GetValues().transpose()]
                
                
                # permute outcomes depending on sidedness 
                
                pert_intensity, pert_type, _ = re.split('(\D+)', trial_name)
                # if M or AL pert
                if pert_intensity in ('5', '10') and pert_type == 'M' \
                    or pert_intensity in ('3', '8') and pert_type == 'AL':
                    # flip
                    print('flip', trial_name, '!')
                    angles[0], angles[1] = angles[1], angles[0]
                    angles[2], angles[3] = angles[3], angles[2]
                    angles[4], angles[5] = angles[5], angles[4]
                    # angles[6][1:3,:] = -angles[6][1:3,:]
                    stability_measures[0] = -stability_measures[0]
                    stability_measures[2] = -stability_measures[2]
                        
                
                
                # # write to txt as tab-spaced csv
                
                # with open("Y:/Martin Zhang, Janelle, Jet/Data/PERT OUTPUTS/P" \
                #           + participant_no + + "/S" \
                #           + session_no + "_" + trial_name + '_' + models[i] + '.txt',
                #           'w') as file:
                    
                with open("D:/Honours data TEST/PERT OUTPUTS/P" \
                          + '_'.join((participant_no, session_no, 
                                   trial_name[:-2], trial_name[-2:], tails[i])) + '.txt',
                          'w') as file:
                    
                    # make tab-spaced delimiter
                    writer = csv.writer(file, delimiter='\t')
                    
                    
                    for angle in angles:
                        for dimension in range(len(angle)):
                            writer.writerow(pro.normalise(angle[dimension, start:end], 
                                                          None))
                    
                    writer.writerow([counter] * 101)
                    
                    writer.writerow([counter_off] * 101)
                    
                    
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
                
                
                
            # %%% determine the spatiotemporals 
            
            # if trial_name != 'BASELINE':
            #     LANK = - acq.GetPoint("LANK").GetValues() / 1000
            #     RANK = - acq.GetPoint("RANK").GetValues() / 1000
                
            #     step_lengths.append(abs(LANK[end, 1] - RANK[end, 1]))
            #     step_widths.append(abs(LANK[end, 0] - RANK[end, 0]))
            #     step_times.append((end - pert) / 200)
            #     names.append(trial_name)
                
                
        
        # %% write out the spatiotemporals 
        
        # spatiotemporals = np.stack((names, step_lengths, step_widths, step_times))
        
        # with open('../Spatiotemporals/' + participant_no + '_' + session_no + '.txt', 'w') as file:
        #     # make tab-spaced delimiter
        #     writer = csv.writer(file, delimiter='\t')
        #     # sort perts into alphabetical order
        #     order = np.argsort(spatiotemporals[0,:])
        #     # write step length, width, time into file
        #     writer.writerows(spatiotemporals[1:4,order])