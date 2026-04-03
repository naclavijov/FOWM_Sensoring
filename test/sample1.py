from scipy.integrate import odeint  
import pandas as pd
import numpy  as np
import matplotlib.pyplot as plt
from matplotlib import rc# Import odeint
from scipy import stats
from scipy.interpolate import interp1d


R=8314
g=9.81
T=298 
M=18
BSW= 13.04
Rol= 0.01*(1000*BSW+885*(100-BSW)) # Liquid Density [kg/m^3]
ALFAgw=0.0188
Romres=891.9523
L=4497
Lt=1639
La=1118
D=0.152
Dt=0.150
Da=0.140
teta=np.pi/4
Hvgl=916
Hpdg=1117
Ht=1279

# Some useful computations 
A  = np.pi*D**2/4              # Área da seção transversal da tubulação subsea (m^2)
Vt = Lt * np.pi*Dt**2/4        # Volume do tubing (m^3)
Va = La * np.pi*Da**2/4        # Volume da seção anular (m^3)
Vr = L * np.pi*D*D/4
fat_Wgc = 101325*M/(293*R)/3600/24
RT = R*T
RT_over_M = R*T/M
g_sin_teta_over_A = g*np.sin(teta)/A
g_Hvgl = g*Hvgl
g_Hvgl_over_Vt = g*Hvgl/Vt
Romres_g_deltaGlPdg = Romres*g*(Hpdg-Hvgl)
Romres_g_deltaWellPdg = Romres*g*(Ht-Hpdg) 
anular_pressure = R*T/M/Va + g*La/Va

mlstill=7.1098207999143210e+02
Cg=     2.3460789880222731e-05
Cout=   5.8137935670717683e-03
Veb=    9.0159519351419036e+01
E=      3.5822558226225404e-02
Kw=     1.0212053760436238e-03
Ka=     1.7666249329670688e-04
Kr=     2.4671647300003357e+02
Vr=     L*np.pi*D*D/4

ssp0 = [ 8912.66572827,  2222.73185827, 20819.83016621,  
        2193.6829795, 1425.25347021, 13349.18978217]


def Velocity(ssp, t, z, mlstill, Cg, Cout, Veb, E, Kw, Ka, Kr, Vr):
    
    """
    Velocity function for the FOWM flow with choke as input and explicit adjusted parameters as args a
    Inputs:
    ssp: State space vector. dx1 NumPy array: ssp=[x, y, z]
    t: Time. Has no effect on the function, we have it as an input so that our
       ODE would be compatible for use with generic integrators from
       scipy.integrate
    z: Choke input
    adjusted parameter: mlstill, Cg, Cout, Veb, E, Kw, Ka, Kr, Vr
    Outputs:
    vel: velocity at ssp. dx1 NumPy array: vel = [dx/dt, dy/dt, dz/dt]
    """

    x1, x2, x3, x4, x5, x6 = ssp  # Read state space points
    
    ## Riser & Pipeline
    Peb   = x1*RT_over_M/Veb                           # Elonged Buble pressure [Pa]
    Prt   = x2*RT_over_M/(Vr - (x3 + mlstill)/Rol)     # Top Riser Pressure [Pa]
    Prb   = Prt + (x3 + mlstill)*g_sin_teta_over_A     # Bottom Riser Pressure [Pa]
    ALFAg = x2/(x2 + x3)                               # Riser Gas Mass Fraction [kg/kg]
    Wout  = Cout*z(t)*np.sqrt((Rol*max(0,(Prt-Ps))))   # Total Mass Flow Out [kg/s]
    Wlout = (1 - ALFAg)*Wout                           # Liquid Mass Flow Out [kg/s]  
    Wgout = ALFAg*Wout                                 # Gas Mass Flow Out [kg/s] 
    Wg    = Cg*max(0,(Peb - Prb))                      # Virtual Valve Mass Flow Out [kg/s]

    # Tubing     
    Vgt    = Vt - x6/Rol                               # Gas Tubing Volume [m³]
    ROgt   = x5/Vgt                                    # Gas Tubing Density [kg/m³]
    ROmt   = (x5 + x6)/Vt                              # Liquid Tubing Density [kg/m³]
    Ptt    = ROgt*RT_over_M                            # Top Tubing Pressure = TPT (ANM Pressure) [Pa]
    Ptb    = Ptt + ROmt*g*Hvgl                         # Bottom Tubing Pressure [Pa]
    Ppdg   = Ptb + Romres_g_deltaGlPdg                 # PDG Pressure [Pa]
    Pbh    = Ppdg + Romres_g_deltaWellPdg              # Bottom Hole Pressure [Pa]
    ALFAgt = x5/(x5 + x6)                              # Tubing Mass Gas Fraction [Pa]
    Wwh    = Kw*np.sqrt(Rol*max(0,(Ptt - Prb)))        # Total Well Head Mass Flow [kg/m³]
    Wwhg   = Wwh*ALFAgt                                # Gas Well Head Mass Flow []
    Wwhl   = Wwh*(1 - ALFAgt)                          # Liquid Well Head Mass Flow
    Wr_pre = Kr*(1 - 0.2*Pbh/Pr - 0.8*(Pbh/Pr)**2)     # Auxiliar Reservoir Mass Flow
    Wr     = max(0,Wr_pre)                             # Reservoir Mass Flow

    # Annular
    Pai  = anular_pressure*x4                          # Annular Pressure
    ROai = Pai/RT_over_M                               # Annular Density
    Wiv  = Ka*np.sqrt(ROai*max(0,(Pai - Ptb)))         # Injection Mas Flow
    
    # Defining flow equations:
    dx1 = (1 - E)*Wwhg - Wg                    # Bubble gas mass
    dx2 = E*Wwhg + Wg - Wgout                  # Riser gas mass
    dx3 = Wwhl - Wlout                         # Riser liquid mass
    dx4 = Wgc - Wiv                            # Annular gas mass
    dx5 = Wr*ALFAgw + Wiv - Wwhg               # Tubing gas mass
    dx6 = Wr*(1 - ALFAgw) - Wwhl               # Tubing liquid mass
        
    # Collect FOWM flow equations in a single NumPy array:
    vel = np.array([dx1,dx2,dx3,dx4,dx5,dx6], float)  # Velocity vector
    return vel

def FOWM(t,ssp,z,Wgc,Pr,Ps,resample = True):
    """
    FOWM output function for the FOWM flow with choke as input and explicit adjusted parameters as args

    Inputs:
    ssp: State space vector. dx1 NumPy array: ssp=[x, y, z]
    t: Time. Has no effect on the function, we have it as an input so that our
       ODE would be compatible for use with generic integrators from
       scipy.integrate
    z: Choke input
    adjusted parameter: mlstill, Cg, Cout, Veb, E, Kw, Ka, Kr, Vr
    resample: Alternative sampling of 1 minute to save data
    
    Outputs:
    y: outputs at ssp. y DataFrame
    """
    if resample == True:
        t_samp = 60 # 1 min
        aux_ = np.arange(0,t.shape[0],60)
    else:
        if type(t)==int:
            None
        else:
            aux_ = np.arange(0,t.shape[0],1)
    
    z  = np.ones(t.shape[0])*z if type(z)!=list else z
    Wgc= np.ones(t.shape[0])*Wgc if type(Wgc)!=list else Wgc
    Pr = np.ones(t.shape[0])*Pr if type(Pr)!=list else Pr
    Ps = np.ones(t.shape[0])*Ps if type(Ps)!=list else Ps
    
    try:
        x1t, x2t, x3t, x4t, x5t, x6t = ssp[:, 0], ssp[:, 1], ssp[:, 2], ssp[:, 3], ssp[:, 4], ssp[:, 5]
    except:
        x1t, x2t, x3t, x4t, x5t, x6t = ssp[0], ssp[1], ssp[2], ssp[3], ssp[4], ssp[5]
    
    # Auxiliar algebric equations
    Prt = x2t*RT_over_M/(Vr-(x3t+mlstill)/Rol)       
    Prb = Prt + (x3t + mlstill)*g_sin_teta_over_A
    Vgt = Vt - x6t/Rol                            
    ROgt = x5t/Vgt                                
    ROmt = (x5t + x6t)/Vt
    Ptt  = ROgt*RT_over_M
    Ptb  = Ptt + ROmt*g*Hvgl
    Ppdg = Ptb + Romres_g_deltaGlPdg
    
    Peb   = x1t*RT_over_M/Veb
    ALFAg = x2t/(x2t + x3t)
    Wout  = [(Cout*z[i]*np.sqrt((Rol*max(0,(Prt[i] - Ps[i]))))) for i in np.arange(0,len(z))]
    Wlout = (1 - ALFAg )*Wout
    Wgout = ALFAg*Wout
    
    #Shaping data
    z = np.round(z[aux_]*100,2)
    Wgc = np.round(Wgc[aux_]/fat_Wgc,2)
    Pr = np.round(Pr[aux_]/1e5,2)
    Ps = np.round(Ps[aux_]/1e5,2)
    Ppdg = np.round(Ppdg[aux_]/1e5,2)
    Prb = np.round(Prb[aux_]/1e5,2)
    Prt = np.round(Prt[aux_]/1e5,2)
    Wlout = np.round(Wlout[aux_],2)
    Wgout = np.round(Wgout[aux_],2)
    
    y = pd.DataFrame(data= np.transpose([z,Wgc,Pr,Ps,Ppdg,Prb,Prt,Wlout, Wgout,
                                         x1t[aux_], x2t[aux_], x3t[aux_], x4t[aux_], x5t[aux_], x6t[aux_]]), 
                     columns = ['Choke','GL','Pr','Ps','PDG','TPT','Ptop','Wlout','Wgout','x1','x2','x3','x4','x5','x6'],
                     index = t[aux_])
    return y

#Figure Visualization Functions
def dynamic_figure(model,medicoes = ['PDG','TPT','Ptop','Wlout'], MV = 'Choke'):
    fig, axs = plt.subplots(len(medicoes),1,figsize=(16,len(medicoes)*2))
    n = 0
    for ax in axs.flat:
        ax.plot(model.index/3600, model[medicoes[n]].values, 'b', label='model')        
        ax.set_ylabel(medicoes[n]+' [bar]')
        if medicoes[n]=='Wlout':
            ax.set_ylabel(medicoes[n]+' [kg/s]')
            ax.set_xlabel('Time [h]')
        else:
            None
        
        ax_ = ax.twinx()
        ax_.plot(model.index/3600,model[MV].values,'r')
        ax_.set_ylabel([MV])
        n=n+1
    plt.show()
Pr     = 2.25e7         # Reservoir Pressure [Pa],
Ps     = 1013250.       # Header Pressure [Pa]
Wgc    = 1.65e5*fat_Wgc # Gaslift feed 

choke_samp = np.array([5,5,8,10,10,11,12,12,12,13,15,14,14,13,17,15,18,18,20,20,19,19,19,21,17,15,13,15,17])*0.01
time_step  = 10 #hours each
tf_sim     = choke_samp.shape[0]*time_step*3600
tArray_sim = np.arange(0,tf_sim) 
choke_sim = [] # np.ones(estimation_data.shape[0]) 
n=0
for i in np.arange(0,tArray_sim.shape[0]):
    choke_sim.append(choke_samp[n])
    if (i%(time_step*3600) == 0) & (i!=0):
        n = n+1 
    else:
        None

z_interpolate_sim = interp1d(tArray_sim, choke_sim, kind='nearest', fill_value="extrapolate")
def z_sim(t):
    return z_interpolate_sim(t)

x_solution0 = odeint(Velocity, ssp0, tArray_sim, args = (z_sim, mlstill, Cg, Cout, Veb, E, Kw, Ka, Kr, Vr),)

fowm_data0 = FOWM(tArray_sim, x_solution0, z_sim(tArray_sim),Wgc,Pr,Ps)

dynamic_figure(fowm_data0)
# fig1.show()