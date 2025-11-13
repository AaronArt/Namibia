'''
Created on 11.11.2014

@author: xs0152
'''

# LST_Frank.py

import numpy as np
from . import planck

def calc_LST_kt1585(lsbt_kt1585, sky_bt, emis_kt1585=0.933):
    """
    Calculate LST for radiometer KT1585 using the given brightness temperatures
    and sky brightness temperature. 
    
    lsbt_kt1585: array of sample BT (K)
    sky_bt: array of sky BT (K)
    emis_kt1585: emissivity for KT1585
    :return: array of LST (K)
    """

    # Center wavelength for KT1585 is ~10.55 microns
    wvl_1585 = 10.55

    # Convert sample BT to spectral radiance
    sample_rad = planck.planck_wvl_t2r(lsbt_kt1585, wvl_1585)

    # Sky radiance from sky_bt
    sky_rad = planck.planck_wvl_t2r(sky_bt, wvl_1585) ### Ask thiss!!

    # According to the radiative transfer formula:
    # F_sky/pi = sky_rad * 1.3
    # ==> The "reflected" portion is (1 - emis)* (F_sky/pi)
    # So the net radiance from the surface = sample_rad - (1 - emis)*F_sky/pi
    # => Then divide by emis to get blackbody radiance => planck -> LST
    net_sfc_rad = (sample_rad - ((1.0 - emis_kt1585) * sky_rad * 1.3)) / emis_kt1585
    # Convert net radiance back to temperature K
    lst_kt1585 = planck.planck_wvl_r2t(net_sfc_rad, wvl_1585)

    return lst_kt1585


def calc_LST_kt1581(lsbt_kt1581, sky_bt, emis_kt1581=0.894):
    """
    Calculate LST for radiometer KT1581 using the given brightness temperatures
    and sky brightness temperature.

    :lsbt_kt1581: array of sample BT (K)
    :sky_bt: array of sky BT (K)
    :emis_kt1581: emissivity for KT1581
    :return: array of LST (K)
    """

    # Center wavelength for KT1581 is 10.0 microns
    wvl_1581 = 10.0

    # Convert sample BT to spectral radiance
    sample_rad = planck.planck_wvl_t2r(lsbt_kt1581, wvl_1581)

    # Sky radiance
    # NOTE: This calculation uses the KT1585 wavelength (10.55um) for the KT1581 sky radiance correction.
    # This is intentional as per supervisor guidance.
    sky_rad = planck.planck_wvl_t2r(sky_bt, 10.55)

    # F_sky/pi = sky_rad * 1.3
    net_sfc_rad = (sample_rad - ((1.0 - emis_kt1581) * sky_rad * 1.3)) / emis_kt1581

    # Convert net radiance back to temperature
    lst_kt1581 = planck.planck_wvl_r2t(net_sfc_rad, wvl_1581)

    return lst_kt1581

