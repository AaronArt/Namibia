'''
Created on 11.11.2014

@author: xs0152
'''
#11.11.14
#this is a programme from Frank to calculate LST; written in IDL transformed for Python
import numpy as np
#functions for Planck's law

# temperature to radiance conversion
def planck_wvl_t2r(t, wvl):

#  Planck radiance function
#   Inputs:
#     t     temperature in Kelvin
#     wvl   wavelength in microns
#   Outputs:
#     r returns spectral radiance in W/(m^2 ster um)
#   print,'Planck t2r'
#   Previous values:
#   c1 = 1.191087D8
#   c2 = 1.43822D4
#   New values from http://library.ssec.wisc.edu/library/coursefiles/02_radiation.pdf
    c1 = 1.191044E8
#   Already corrected for wavelength in micron:
    c2 = 1.438769E4
    r = np.ma.zeros(len(t))*-32768
    for x in range(len(t)):
        r[x] = c1*(wvl)**(-5)/(np.ma.exp(c2/(wvl*t[x]))-1.0)
    return(r)


#radiance to temperature conversion
def planck_wvl_r2t(r, wvl):
#   Planck radiance function
#   Inputs:
#     r         radiance in W/(m^2 ster um)
#     wvl       wavelength in microns
#   Outputs:
#     t returns temperature in K
#   print,'Planck r2t'
#   Previous values:
#   c1 = 1.191087D8
#   c2 = 1.43822D4
#   New values from http://library.ssec.wisc.edu/library/coursefiles/02_radiation.pdf
    c1 = 1.191044E8
#  Already corrected for wavelength in micron:
    c2 = 1.438769E4
    t = np.ma.zeros(len(r))*-32768
    for x in range(len(r)):
        t[x] = c2/(wvl*np.ma.log(c1*(wvl)**(-5)/r[x]+1.0))
    return(t)



