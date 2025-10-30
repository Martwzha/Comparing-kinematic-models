# -*- coding: utf-8 -*-
"""
Purpose:     
Author: Martin Zhang
Date created: %(date)

"""

import ctypes 
import matplotlib.pyplot as plt
import numpy as np
import spm1d 



# %% determine support phases of gait cycle
def feet_to_support(l_on, l_off, r_on, r_off, remove_leading_toe=False):
    """
    
    Parameters
    ----------
    l_on : [[bool]]
        Array of False's with sporadic True's indicating the moment 
        the left foot strikes the ground.
    l_off : [[bool]]
        Same as above, for when the left foot departs the ground. 
    r_on : [[bool]]
        Same as above, for right foot.
    r_off : [[bool]]
        Same as above, for right foot.
    remove_leading_toe : [bool], optional
        Whether to remove any toe-off events that occur before the 
        first heel strike. Sometimes done for compatibility with 
        other scripts. The default is False.

    Returns
    -------
    l_support : [[bool]]
        Array with True's for the entire duration that the left foot
        is on the ground. 
    r_support : [[bool]]
        Same as above for right foot. 
    double_support : [[bool]]
        Same as above for both feet. 

    """
    
    # if want to remove any toe-offs that occur before the first heel strike
    if remove_leading_toe:
        # determine frame of first heel strike 
        first_heel = min(np.argmax(l_on), np.argmax(r_on))
        # set to 0 any toe-off events that precedes first heel
        while np.argmax(l_off) < first_heel:
            l_off[np.argmax(l_off)] = 0
        while np.argmax(r_off) < first_heel:
            r_off[np.argmax(r_off)] = 0
    
    
    
    # initialise boolean masks for when either foot is on the ground 
    l_support = foot_to_support(l_on, l_off)
    r_support = foot_to_support(r_on, r_off)
        
    # merge both sides to obtain times of double support 
    double_support = np.logical_and(l_support, r_support)
    
    
    return l_support, r_support, double_support





# %% determine support phases for one foot
def foot_to_support(on, off):
    """
    
    Parameters
    ----------
    on : [[bool]]
        Array of False's with sporadic True's indicating the moment 
        a foot strikes the ground.
    off : [[bool]]
        Same as above for when the foot leaves the ground. 

    Returns
    -------
    out : [[bool]]
        Array with True's for the entire duration that the foot
        is on the ground. 

    """
    
    trial_length = len(on)
    
    
    # create variable to record index of last heel strike and last toe off
    last_heel = 0
    last_toe = 0
    
    # initialise output variable 
    out = np.full(trial_length, False)
    
    
    # scan through positions
    for i in range(trial_length):
        # update last heel strike
        if on[i]:
            last_heel = i
        # update last toe off 
        if off[i]:
            last_toe = i
            
            # fill from last heel to last (current) toe with True's
            out[last_heel:i+1] = [True] * (last_toe - last_heel + 1)
            
        # if last event is a heel strike, populate remainder of series with 
        # True's as the foot doesn't come back off
        if i == trial_length - 1 and last_heel > last_toe:
            out[last_heel:] = [True] * (trial_length - last_heel)
            
    return out



# TESTER
# l_on = [False, False, True, False, False, False, True, False, False, False]
# l_off = [False, False, False, False, True, False, False, False, False, False]
# r_on = [False] * 10
# r_off = [False] * 10

# a, b, c = feet_to_support(l_on, l_off, r_on, r_off)




# %% determine BoS 
def support_to_BoS(l_support, r_support, double_support,
               l_low, l_high, r_low, r_high):
    """

    Parameters
    ----------
    l_support : [[bool]]
        Array with True's for the entire duration that the left foot
        is on the ground. 
    r_support : [[bool]]
        Same as above for right foot. 
    double_support : [[bool]]
        Same as above for both feet. 
    l_low : [[float]]
        Array of position of the lower bound of the left foot 
        base of support. 
    l_high : [[float]]
        Same as above for upper bound. 
    r_low : [[float]]
        Same as above for right foot. 
    r_high : [[float]]
        Same as above for right foot. 

    Returns
    -------
    BoS_lower : [[float]]
        Array of position of the lower bound of base of support 
        as it varies across the gait cycle 
    BoS_upper : [[float]]
        Same as above for upper bound

    """
    
    
    trial_length = len(l_support)
    
    # initialise BoS arrays 
    BoS_lower = np.zeros(trial_length)
    BoS_upper = np.zeros(trial_length)
    
    # when left foot is on, BoS_lower is lower bound of left foot
    BoS_lower[l_support] = l_low[l_support]
    # when right foot is on, BoS_lower is lower bound of right foot
    BoS_lower[r_support] = r_low[r_support]
    # overwrite times of double support to be the minimum of left and right 
    # foot positions 
    BoS_lower[double_support] = np.where(l_low < r_low, 
                                         l_low, r_low)[double_support]
    
    # repeat for RHS... 
    BoS_upper[l_support] = l_high[l_support]
    BoS_upper[r_support] = r_high[r_support]
    BoS_upper[double_support] = np.where(l_high > r_high, 
                                         l_high, r_high)[double_support]
    
    return BoS_lower, BoS_upper





# %% get foot events
def get_events(acq):
    """

    Parameters
    ----------
    acq : btkAcquisition
        Acquisition data produced by biomechanical toolkit related to 
        a biomechanical acquisition. 

    Returns
    -------
    l_heel_strike : [[bool]]
        Array of False's with sporadic True's indicating the moment 
        the left foot strikes the ground.
    r_heel_strike : [[bool]]
        Same as above, for right foot.
    l_toe_off : [[bool]]
        Same as above, for when the left foot departs the ground.
    r_toe_off : [[bool]]
        Same as above, for right foot.
    pert : int
        Index at which a perturbation occurs. 
    med : bool 
        Representing whether the trial is a mediolateral perturbation 

    """
    
    
    # create iterator pointing to each event 
    events = acq.GetEvents().Begin()
    
    # helpful params
    num_events = acq.GetEventNumber()
    trial_length = acq.GetPointFrameNumber()
    trial_start = acq.GetFirstFrame()
    
    # initialise boolean arrays
    l_heel_strike = np.full(trial_length, False)
    r_heel_strike = np.full(trial_length, False)
    l_toe_off = np.full(trial_length, False)
    r_toe_off = np.full(trial_length, False)
    pert = 0
    med = False
    
    # populate arrays 
    for i in range(num_events):
        event = events.value()
        
        if event.GetLabel() == 'Foot Strike':
            if event.GetContext() == 'Left': 
                l_heel_strike[event.GetFrame() - trial_start - 1] = True
            else:
                r_heel_strike[event.GetFrame() - trial_start - 1] = True
                
        if event.GetLabel() == 'Foot Off': 
            if event.GetContext() == 'Left': 
                l_toe_off[event.GetFrame() - trial_start - 1] = True
            else:
                r_toe_off[event.GetFrame() - trial_start - 1] = True
        
        if event.GetLabel() in {'3ACC', '8ACC', 'LoACC', 'HiACC'}: # changed acc pert names midway through trial
            pert = event.GetFrame() - trial_start - 1
        elif event.GetLabel() in {'5M', '5L', '10M', '10L'}:
            pert = event.GetFrame() - trial_start - 1
            med = event.GetLabel()
            
        # increment iterator to next event 
        events.incr()
        
        
    return l_heel_strike, r_heel_strike, l_toe_off, r_toe_off, pert, med







# %% leg length from markers
def marker_leg_length(LANK, RANK, CoM):
    """
    
    Parameters
    ----------
    LANK : [[float]]
        Array of positions of left ankle marker. 
    RANK : [[float]]
        Same as above for right ankle. 
    CoM : [[float]]
        Same as above for centre of mass position 

    Returns
    -------
    leg_length : float
        Leg length, calculated as mean of distance between CoM 
        and ankle, between legs over the length of the trial. 

    """
    
    
    # Calculate leg length as average over trial between legs
    left_leg_length = np.mean(np.sqrt(np.sum((CoM - LANK) ** 2, 1))) 
    right_leg_length = np.mean(np.sqrt(np.sum((CoM - RANK) ** 2, 1))) 
    leg_length = (left_leg_length + right_leg_length) / 2
    
    return leg_length





# %% use Hof's definition of leg length - 1.2 * trochanteric height 
def scaled_leg_length(LASI, RASI, LANK, RANK):
    left_leg_length = np.mean(np.sqrt(np.sum((LASI - LANK) ** 2, 1))) \
                        + np.mean(LANK[:,2])
    right_leg_length = np.mean(np.sqrt(np.sum((RASI - RANK) ** 2, 1))) \
                        + np.mean(RANK[:,2])
    leg_length = (left_leg_length + right_leg_length) / 2 
    
    return leg_length





# %% calc XCoM



def calc_XCoM(CoM_array, leg_length, spacing, belt_speed, vel_array=0):
    """

    Parameters
    ----------
    CoM_array : [[float]]
        Array of positions of centre of mass. 
    leg_length : float
        Leg length. 
    vel_array : TYPE, optional
        Array of velocity of CoM. MUST be included if calculating 
        for ML PERTURBATIONS. The default is 0.
    belt_speed : float, optional
        Speed at which the treadmill is set. DO NOT GIVE if calculating
        for ML PERTURBATIONS. The default is 0.

    Returns
    -------
    XCoM : [[float]]
       Array of positions of extrapolated centre of mass. 

    """
    
    
    GRAVITY = 9.81
    
    # calculate velocity array if not given
    vel_array = np.gradient(CoM_array, spacing) \
                    if not vel_array else vel_array
    
    # modify velocity array to accomodate treadmill speed or ML perturbations
    vel_array += belt_speed 
    
    
    # compute XCoM
    XCoM = CoM_array + vel_array / np.sqrt(GRAVITY / leg_length)
    
    return XCoM





# %% yes or no 
def yes_or_no():
    # create textbox for check
    check = ctypes.windll.user32.MessageBoxW(0, "Looks ok?", "Graph check", 4) # 6 yes 7 no
    
    # append appropriate interpretation to list 
    if check == 6:
        return True
    else:
        return False
    
    



# %% find trace after one step 
def recovery_step_interval(pert, left_strike, right_strike):
    # slice the foot strike arrays up to the perturbation 
    lefts = left_strike[:pert+1]
    rights = right_strike[:pert+1]
    
    # find the index of the first footstrike counting from the end 
    start = pert 
    while not lefts[start] and not rights[start] and pert != 0:
        start -= 1
    
    # if said strike happens on the left side, obtain the left-sided 
    # remainder of the footstrikes 
    if lefts[start]:
        trail = left_strike[pert+1:]
    # else right 
    else:
        trail = right_strike[pert+1:]
    # find the first footstrike of the same foot that happens after pert 
    end = pert + np.argmax(trail) + 1
    
    return start, end
        
    
    
# print(recovery_step_interval(
#     3, 
#     [0,0,0,1,0,0,0,1,0,0], 
#     [0,0,1,0,0,1,0,0,0,1]
#     ))
   
    
   
    
   
# %% normalise a waveform 
def normalise(waveform, manner, *args):
    GRAVITY = 9.8
    
    yinterp = spm1d.util.interp(waveform, Q=101)
    mean_y = np.mean(yinterp)
    
    if manner == 'kinem':
        # args[0]: bodymass 
        return yinterp / args[0] * 70
    # elif manner == 'CoM':
    #     return yinterp - mean_y
    elif manner == 'XCoM':
        # args[0]: leg length 
        # args[1]: 'AP' or 'ML' 
        if args[1] == 'AP':
            pendulum_length = args[0] * 1.24
        elif args[1] == 'ML':
            pendulum_length = args[0] * 1.34
        return (yinterp - mean_y) / np.sqrt(GRAVITY / pendulum_length)
    elif manner in ('CoM', 'vCoM', 'MoS'):
        # args[0]: leg length 
        # args[1]: 'AP' or 'ML' 
        if args[1] == 'AP':
            pendulum_length = args[0] * 1.24
        elif args[1] == 'ML':
            pendulum_length = args[0] * 1.34
        
        # if manner == 'CoM' and args[1] == 'AP':
        if manner == 'CoM':
            return (yinterp - mean_y) / pendulum_length
        else: 
            return (yinterp) / pendulum_length
    else:
        return yinterp
        
    





# %% visualise MoS and other variables for a trial 
def MoS_visual(acq, method, leg_length, filename,
               CoM=0, spacing=0.005, belt_speed=1.2, check=True):
    """

    Parameters
    ----------
    acq : btkAcquisition
        Acquisition data produced by biomechanical toolkit related to 
        a biomechanical acquisition. Corresponding to file/trial to 
        be visualised. 
    leg_length : float
        Leg length, canonically trochanteric height. Note that (according 
        to Curtze et al) this is scaled differently for AP/ML XCoM. 
    method : string
        Biomechanical model or method used to compute CoM. 
    spacing : float, optional
        Number of data points por second in CoM series. 
        The default is 200.
    belt_speed : float, optional
        Speed of belt. The default is 1.2.

    Returns
    -------
    None.

    """
    
    
    # %%% read in values
    metadata = acq.GetMetaData()
    
    
    # Compute trial characteristics  
    trial_length = acq.GetPointFrameNumber()    
    trial_timeseries = np.linspace(0, trial_length/200, trial_length, 
                                   endpoint=False)
    
    
    # Pull foot marker data
    LTOE = - acq.GetPoint("LTOE").GetValues()[:,1] / 1000
    RTOE = - acq.GetPoint("RTOE").GetValues()[:,1] / 1000
    LANK = - acq.GetPoint("LANK").GetValues()[:,0] / 1000
    RANK = - acq.GetPoint("RANK").GetValues()[:,0] / 1000
    LHEE = - acq.GetPoint("LHEE").GetValues()[:,1] / 1000
    RHEE = - acq.GetPoint("RHEE").GetValues()[:,1] / 1000
    # read in medial malleolus positions if they exist
    try:
        LMED = - acq.GetPoint("LMED").GetValues()[:,0] / 1000
    except RuntimeError:
        # if not, infer based on ankle width
        lank_width = metadata.GetChild('PROCESSING')\
                        .GetChild('LAnkleWidth').GetInfo().ToDouble()[0] / 1000
        LMED = LANK + lank_width
    try:
        RMED = - acq.GetPoint("RMED").GetValues()[:,0] / 1000
    except RuntimeError:
        # if not, infer based on ankle width 
        rank_width = metadata.GetChild('PROCESSING')\
                        .GetChild('RAnkleWidth').GetInfo().ToDouble()[0] / 1000
        RMED = RANK - rank_width
        
    if method == 'PiG' or method == '':
        CoM = - acq.GetPoint("CentreOfMass").GetValues() / 1000
    elif method == 'CGM2' or method == '__CGM2':
        CoM = - acq.GetPoint("CentreOfMass__CGM2").GetValues() / 1000
    

    
    # %%% calculate MoS 
    
    # get arrays of foot events
    l_heel_strike, r_heel_strike, \
    l_toe_off, r_toe_off, pert, med = get_events(acq)
    
    
    # compute gait cycle boolean masks 
    l_support, r_support, double_support = feet_to_support(
                                            l_heel_strike, l_toe_off, 
                                            r_heel_strike, r_toe_off)
    
    
    # compute BoS
    BoS_post, BoS_ant = support_to_BoS(l_support, r_support, double_support,
                                       LHEE, LTOE, RHEE, RTOE)
    BoS_left, BoS_right = support_to_BoS(l_support, r_support, double_support,
                                         LANK, LMED, RMED, RANK)
    
    
    # extract components of CoM and compute XCoM 
    CoMy = CoM[:,1]
    CoMx = CoM[:,0]
    CoMxvel = np.zeros_like(CoMx)
    XCoMy = calc_XCoM(CoMy, leg_length * 1.24, spacing, belt_speed)
    
    # determine AP MoS 
    MoS_ant = BoS_ant - XCoMy
    MoS_post = BoS_post - XCoMy
    
    
    # if the perturbation is mediolateral, create a velocity array 
    if med:
        # med is in the format (5M, 5L, 10M, 10L) 
        # take the last character to determine which direction the pert is in
        if med[:-1] == '5':
            with open('low_profile.txt', 'r') as file:
                # read the velocity profile from file
                vel = np.array([float(line.split()[1]) for line in file])[::5]
                # if the perturbation is to the left, add vel else subtract
                if med[-1] == 'L':
                    CoMxvel[pert:pert + 58] = vel
                else:
                    CoMxvel[pert:pert + 58] = - vel
        else: 
            with open('high_profile.txt', 'r') as file:
                # read the velocity profile from file
                vel = np.array([float(line.split()[1]) for line in file])[::5]
                # if the perturbation is to the left, add vel else subtract
                if med[-1] == 'L':
                    CoMxvel[pert:pert + 93] = vel
                else:
                    CoMxvel[pert:pert + 93] = - vel
        
    # compute ML XCoM using potentially modified CoMxvel and 
    # subsequent MoS
    XCoMx = calc_XCoM(CoMx, leg_length * 1.34, spacing, CoMxvel)
    
    
    
    # compute ML MoS 
    MoS_ML = np.zeros(trial_length)
    last_single = str()
    for i in range(trial_length):
        if l_support[i] and not r_support[i]:
            MoS_ML[i] = XCoMx[i] - LANK[i]
            last_single = 'l'
        if r_support[i] and not l_support[i]:
            MoS_ML[i] = RANK[i] - XCoMx[i] 
            last_single = 'r'
        if l_support[i] and r_support[i]:
            if last_single == 'l':
                MoS_ML[i] = RANK[i] - XCoMx[i] 
            else:
                MoS_ML[i] = XCoMx[i] - LANK[i]
    
    
    
    
    # %%% plotting 
    if check: 
        fig, axs = plt.subplots(4, sharex=True, figsize=(11.7,9.6))
        
        axs[0].plot(trial_timeseries, MoS_ant)
        axs[0].plot(trial_timeseries, MoS_post)
        axs[0].axvline(x = pert/200, dashes=(5,5), c = 'black')
        
        axs[1].plot(trial_timeseries, XCoMy)
        axs[1].plot(trial_timeseries, CoMy)
        axs[1].plot(trial_timeseries, LTOE)
        axs[1].plot(trial_timeseries, LHEE)
        axs[1].axvline(x = pert/200, dashes=(5,5), c = 'black')
        
        axs[2].plot(trial_timeseries, MoS_ML )
        axs[2].axvline(x = pert/200, dashes=(5,5), c = 'black')
        
        axs[3].plot(trial_timeseries, XCoMx)
        axs[3].plot(trial_timeseries, CoMx)
        axs[3].plot(trial_timeseries, LANK)
        axs[3].plot(trial_timeseries, LMED)
        # axs[3].plot(trial_timeseries, RANK)
        # axs[3].plot(trial_timeseries, RMED)
        axs[3].axvline(x = pert/200, dashes=(5,5), c = 'black')
        
        
        axs[0].legend(['MoS_ant', 'MoS_post'], loc=(1.01,0.2))
        axs[1].legend(['XCoM', 'CoM','LTOE', 'LHEE'], loc=(1.01,0.05))
        axs[2].legend(['MoS_ML'], loc=(1.01,0.2))
        axs[3].legend(['XCoM', 'CoM', 'LANK', 'LMED'], loc=(1.01,0.05))
        
        fig.supxlabel('Time (s)')
        axs[0].set_ylabel('AP Position (m)')
        axs[1].set_ylabel('AP Position (m)')
        axs[2].set_ylabel('ML Position (m)')
        axs[3].set_ylabel('ML Position (m)')
        fig.suptitle(filename.split('/')[-1].split('\\')[-1][:-4] \
                     + ' by ' + method, fontsize='xx-large')
    
    
        plt.show()
        plt.close()
    
    
    
    
    # %%% good or not 
        if yes_or_no():
            return CoMx, CoMy, XCoMx, XCoMy, \
                        MoS_ant, MoS_post, MoS_ML 
        else:
            return None, None, None, None, None, None, None
    else:
        return CoMx, CoMy, XCoMx, XCoMy, \
                    MoS_ant, MoS_post, MoS_ML 




# %% slice up the baseline 

def segment_baseline(acq):
    l_strike, r_strike, _, r_toe_off, _, _ = get_events(acq)
    
    gait_cycles = [] 
    counters = []
    counter_offs = []
    pert = 0
    
    while pert < np.where(l_strike)[0][-1] and pert < np.where(r_strike)[0][-1]:
        start, end = recovery_step_interval(pert, l_strike, r_strike)
        pert = end 
        gait_cycles.append((start, end))
        
        left_strikes = np.where(l_strike)[0]
        counter_step = np.min(left_strikes[left_strikes > start])
        counters.append((counter_step - start) / (end - start))
        # print((counter_step - start) / (end - start))
        
        right_offs = np.where(r_toe_off)[0]
        counter_off_step = np.min(right_offs[right_offs > start])
        counter_offs.append((counter_off_step - start) / (end - start))
        
        
    # return the outputs, ditching the first element which is an incomplete step
    return gait_cycles[1:], counters[1:], counter_offs[1:]



