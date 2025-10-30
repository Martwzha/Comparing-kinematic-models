# -*- coding: utf-8 -*-
"""
Purpose:     
Author: Martin Zhang
Date created: Sun Sep  7 20:46:12 2025

"""

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd 
import pingouin as pg


participants = ('P15', 'P14', 'P13', 'P12', 'P11', 'P10', 'P09', 'P08', 'P07', 'P06', 'P05', 'P04', 'P03', 'P02')
# participants = ('P15', 'P14', 'P13', 'P12', 'P11', 'P09', 'P08', 'P07', 'P06', 'P05', 'P04', 'P03', 'P02')
# participants = ('P12',)
sessions = ('1', '2')
# perts = ('8AR',)
perts = ('10L',)
replicates = ('01', '02', '03')
models = ('', '__CGM2')

count = len(participants) * len(sessions) * len(perts) \
        * len(replicates) * len(models)


configs = [(participant, session, pert, replicate, model) \
            for participant in participants \
            for session in sessions \
            for pert in perts \
            for replicate in replicates \
            for model in models]

outcomes = ['LHipSagMax', 'LHipSagROM', 
      'LHipCorMax', 'LHipCorROM', 
      'LHipTraMax', 'LHipTraROM', 
      'RHipSagMax', 'RHipSagROM', 
      'RHipCorMax', 'RHipCorROM', 
      'RHipTraMax', 'RHipTraROM', 
      'LKneSagMax', 'LKneSagROM', 
      'LKneCorMax', 'LKneCorROM', 
      'LKneTraMax', 'LKneTraROM', 
      'RKneSagMax', 'RKneSagROM', 
      'RKneCorMax', 'RKneCorROM', 
      'RKneTraMax', 'RKneTraROM', 
      'LAnkSagMax', 'LAnkSagROM', 
      'LAnkCorMax', 'LAnkCorROM', 
      'LAnkTraMax', 'LAnkTraROM', 
      'RAnkSagMax', 'RAnkSagROM', 
      'RAnkCorMax', 'RAnkCorROM', 
      'RAnkTraMax', 'RAnkTraROM', 
      'TrnkSagMax', 'TrnkSagROM', 
      'TrnkCorMax', 'TrnkCorROM', 
      'TrnkTraMax', 'TrnkTraROM', 
      'MLCoMMax', 'MLCoMROM',
      'APCoMMax', 'APCoMROM', 
      'MLXCoMMax', 'MLXCoMROM',
      'APXCoMMax', 'APXCoMROM', 
      # dynamic stability
      'AntMoSMin', 'AntMoSStep', 
      'PosMosMin', 'PosMosStep', 
      'MLMoSMax', 'MLMoSStep']


df = {# id
      'participant' : [],
      'session' : [],
      'pert' : [], 
      'replicate' : [],
      'model' : [], 
      'pt_ses_pt_rep_id' : [], 
      'pt_pt_id' : [], 
      # spatiotemporal
      # 'step length' : [], 
      # 'step width' : [], 
      # 'step time' : [], 
      # segment kinematics 
      'LHipSagMax' : [], 'LHipSagROM' : [], 
      'LHipCorMax' : [], 'LHipCorROM' : [], 
      'LHipTraMax' : [], 'LHipTraROM' : [], 
      'RHipSagMax' : [], 'RHipSagROM' : [], 
      'RHipCorMax' : [], 'RHipCorROM' : [], 
      'RHipTraMax' : [], 'RHipTraROM' : [], 
      'LKneSagMax' : [], 'LKneSagROM' : [], 
      'LKneCorMax' : [], 'LKneCorROM' : [], 
      'LKneTraMax' : [], 'LKneTraROM' : [], 
      'RKneSagMax' : [], 'RKneSagROM' : [], 
      'RKneCorMax' : [], 'RKneCorROM' : [], 
      'RKneTraMax' : [], 'RKneTraROM' : [], 
      'LAnkSagMax' : [], 'LAnkSagROM' : [], 
      'LAnkCorMax' : [], 'LAnkCorROM' : [], 
      'LAnkTraMax' : [], 'LAnkTraROM' : [], 
      'RAnkSagMax' : [], 'RAnkSagROM' : [], 
      'RAnkCorMax' : [], 'RAnkCorROM' : [], 
      'RAnkTraMax' : [], 'RAnkTraROM' : [], 
      'TrnkSagMax' : [], 'TrnkSagROM' : [], 
      'TrnkCorMax' : [], 'TrnkCorROM' : [], 
      'TrnkTraMax' : [], 'TrnkTraROM' : [], 
      'MLCoMMax' : [], 'MLCoMROM' : [],
      'APCoMMax' : [], 'APCoMROM' : [], 
      'MLXCoMMax' : [], 'MLXCoMROM' : [],
      'APXCoMMax' : [], 'APXCoMROM' : [], 
      # dynamic stability
      'AntMoSMin' : [], 
      'AntMoSStep' : [], 
      'PosMosMin' : [], 
      'PosMosStep' : [], 
      'MLMoSMax' : [], 
      'MLMoSStep' : []
      }
    
for participant, session, pert, replicate, model in configs:
    # read in the data
    filepath = '../PERT OUTPUTS/' \
        + '_'.join((participant, session, pert, replicate, model)) + '.txt'
    try:
        data = np.loadtxt(filepath)
    except FileNotFoundError:
        print(filepath, 'doesn\'t exist!')
        continue 
    
    
    # initialise identifier
    df['participant'].append(participants.index(participant))
    df['session'].append(sessions.index(session))
    df['pert'].append(perts.index(pert))
    df['replicate'].append(replicates.index(replicate))
    df['model'].append(models.index(model))
    
    # get pair-/tripletwise identifiers
    df['pt_ses_pt_rep_id'].append(participant + session + pert + replicate)
    df['pt_pt_id'].append(participant + pert) 

    
    # populate the df
    for i, row in enumerate(data):
        # if it's a kinematic measure
        if i < 21:
            maxval = np.max(row)
            minval = np.min(row)
            
            # get the max and ROM
            df[outcomes[2*i]].append(maxval)
            df[outcomes[2*i+1]].append(maxval - minval)
        elif i == 21:
            on = int(row[0] * 101)
        elif i == 22:
            off = int(row[0] * 101)
        elif i < 27:
            maxval = np.max(row)
            minval = np.min(row)
            
            # get the max and ROM
            df[outcomes[2*(i-2)]].append(maxval)
            df[outcomes[2*i-3]].append(maxval - minval)
        elif i < 28: 
            df[outcomes[2*(i-2)]].append(row[on - 1])
            df[outcomes[2*i-3]].append(row[on + 1])
        elif i < 29:
            df[outcomes[2*(i-2)]].append(row[off - 1])
            df[outcomes[2*i-3]].append(row[off + 1])
        else: 
            df[outcomes[2*(i-2)]].append(row[on - 1])
            df[outcomes[2*i-3]].append(row[on + 1])
        
    
    
    # tester plot 
    # if model == '':
    #     plt.plot(data[-1])
    
    # plt.plot(data[-2])
    # plt.axvline(data[22][0] * 101)
    
    
    
    
    
    
data = pd.DataFrame(df)


# ICC, CI, r for PiG vs CGM2, intra-rater PiG, intra-rater CGM2 
ICC_single = {'measure' : outcomes,
            'ICC_intermodel' : [],
            'CI_intermodel' : [],
            'SEM_intermodel' : [], 
            'ICC_0' : [],
            'CI_0' : [],
            'SEM_0' : [], 
            'ICC_1' : [],
            'CI_1' : [], 
            'SEM_1' : [], 
    }
ICC_avg = {'measure' : outcomes,
            'ICC_intermodel' : [],
            'CI_intermodel' : [],
            # 'r_intermodel' : [], 
            'ICC_0' : [],
            'CI_0' : [],
            # 'r_0' : [], 
            'ICC_1' : [],
            'CI_1' : [], 
            # 'r_1' : [], 
    }


#%% 
# INTER-MODEL AGREEMENT 
with PdfPages('../Plots/Perturbation intermodel ' + perts[0] + '.pdf') as pdf:
    for outcome in outcomes: 
        # calculate single measure ICC
        stat_single = pg.intraclass_corr(data, 
                           targets='pt_ses_pt_rep_id', 
                           raters='model', 
                           ratings=outcome)
        # append to  output variable
        ICC_single['ICC_intermodel'].append(stat_single['ICC'][1])
        ICC_single['CI_intermodel'].append(stat_single['CI95%'][1])
        
        
        # Pearson correlation 
        # ICC_single['r_intermodel'].append(pg.corr(df[outcome][::2], 
        #                                           df[outcome][1::2])['r'].iloc[0])
        # SEM measurement
        sds = np.std(np.stack((data[data['model'] == 0][outcome], 
                               data[data['model'] == 1][outcome])), axis=0)
        SEM = np.sqrt(np.mean(sds ** 2))
        ICC_single['SEM_intermodel'].append(SEM)
        
        
        # calculate average measure ICC
        stat_avg = pg.intraclass_corr(data, 
                            targets='pt_ses_pt_rep_id', 
                            raters='model', 
                            ratings=outcome)
        # append
        ICC_avg['ICC_intermodel'].append(stat_avg['ICC'][4])
        ICC_avg['CI_intermodel'].append(stat_avg['CI95%'][4])
        
        
    
        
    
        # # initialise 1x3 figure
        # plt.figure( figsize=(11, 4) )
        # plt.suptitle(outcome + '    ICC=' + str(stat_single['ICC'][1].round(3))\
        #               + '   CI95%=' + str(stat_single['CI95%'][1].round(3)))
        # # qqplot
        # ax = plt.axes( (0.05, 0.125, 0.27, 0.75) )
        # lm = pg.linear_regression(data[['participant', 'session', 'pert', 'replicate', 'model']], 
        #                           data[outcome])
        # pg.qqplot(lm.residuals_)
        # # scatterplot
        # ax = plt.axes((0.36,0.125,0.27,0.75))
        # for i in range(len(participants)):
        #     trials = len(sessions) * len(perts) * len(replicates) * len(models)
        #     plt.scatter(data[data['model'] == 0][outcome], 
        #                 data[data['model'] == 1][outcome])
        # # BA plot
        # ax = plt.axes((0.68,0.125,0.27,0.75))
        # pg.plot_blandaltman(data[data['model']==0][outcome], 
        #                     data[data['model']==1][outcome])
        
        
        
        # # BA plot
        # plt.title(outcome)
        # pg.plot_blandaltman(data[data['model']==0][outcome], 
        #                     data[data['model']==1][outcome])
        # plt.xlabel('Mean between models')
        # plt.ylabel('Difference between models')
        
        
        
        # pdf.savefig()
        # plt.show()
        plt.close()





# %% 
# INTRA-MODEL INTER-RATER RELIABILITY 

data = data.drop(data[data['participant'] == 5].index)

for j in range(2):
    # 0 for PiG, 1 for CGM2 
    # isolate PiG/CGM2 data 
    sub_data = data[data['model']==j]
    tail = str(j)
    
    
    with PdfPages('../Plots/Perturbation intramodel_' \
                  + perts[0] + tail + '.pdf') as pdf:
    
        for outcome in outcomes: 
            # calculate single measure ICC
            stat_single = pg.intraclass_corr(sub_data, 
                                targets='pt_pt_id', 
                                raters='session', 
                                ratings=outcome)
            # append to data variable
            ICC_single['ICC_'+tail].append(stat_single['ICC'][1])
            ICC_single['CI_'+tail].append(stat_single['CI95%'][1])
            
            sub_sub_data = sub_data.pivot_table(values=outcome, 
                                                index='participant', 
                                                columns='session')
            sds = np.std(sub_sub_data, axis=1)
            SEM = np.sqrt(np.mean(sds ** 2))
            ICC_single['SEM_'+tail].append(SEM)
            
            
            # calculate average measure ICC
            stat_avg = pg.intraclass_corr(sub_data, 
                                targets='pt_pt_id', 
                                raters='session', 
                                ratings=outcome)
            # append
            ICC_avg['ICC_'+tail].append(stat_avg['ICC'][4])
            ICC_avg['CI_'+tail].append(stat_avg['CI95%'][4])
    
        
        
    
            # # initialise 1x3 figure
            # plt.figure( figsize=(11, 4) )
            # plt.suptitle(outcome + '    ICC=' + str(stat_single['ICC'][1].round(3))\
            #              + '   CI95%=' + str(stat_single['CI95%'][1].round(3)))
            # # qqplot
            # ax = plt.axes( (0.05, 0.125, 0.27, 0.75) )
            # pg.qqplot(df[outcome])
            # # scatterplot
            # ax = plt.axes((0.36,0.125,0.27,0.75))
            # for i in range(len(participants)):
            #     trials = len(sessions) * len(replicates) * len(models)
            #     plt.scatter(sub_data[sub_data['session']==0][sub_data['participant']==i][outcome], 
            #                 sub_data[sub_data['session']==1][sub_data['participant']==i][outcome])
            # # BA plot
            # ax = plt.axes((0.68,0.125,0.27,0.75))
            # pg.plot_blandaltman(sub_data[sub_data['session']==0][outcome], 
            #                     sub_data[sub_data['session']==1][outcome])
            
            
            
            # pdf.savefig()
            # plt.show()
            plt.close()


# %% 
    
ICC_single = pd.DataFrame(ICC_single)
ICC_single['blank'] = [None] * 56
    
wanted = [6,8,10,18,20,22,30,32,1,
          7,9,11,19,21,23,31,33,1,
          42,44,46,48,1,
            43,45,47,49,1,
          55,51,53]
wanted = [0,2,4,12,14,16,24,26,1,
          1,3,5,13,15,17,25,27,1,
          42,44,46,48,1,
          43,45,47,49,1,
          55,51,53]
column_order = [4,7,10,
                5,8,10,
                6,9,10]

ICC_single.iloc[wanted, column_order].to_csv('../Plots/Perturbation intramodel ' + perts[0] + ' ICC.txt', 
                                              sep='\t', header=False, index=False)


ICC_single.iloc[wanted, [1,2,3]].to_csv('../Plots/Perturbation intermodel ' + perts[0] + ' ICC.txt', 
                                              sep='\t', header=False, index=False)


