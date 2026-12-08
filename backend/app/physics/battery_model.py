
"""
TwinGrid - Battery Model
Defines battery properties and charging heat generation.
"""

import numpy as np


# --------------------------------------------------
# BATTERY CONSTANTS
# --------------------------------------------------

CELL_HEAT_CAPACITY = 900.0

BASE_INTERNAL_RESISTANCE = 0.012

REFERENCE_TEMPERATURE = 25.0

REFERENCE_SOC = 50.0

TEMP_RESISTANCE_FACTOR = 0.003

SOC_RESISTANCE_FACTOR = 0.20


# --------------------------------------------------
# CHARGING CURRENT
# --------------------------------------------------

CHARGING_CURRENTS = {
    "idle": 0.0,
    "normal": 5.0,
    "fast": 10.0,
    "back_to_back_fast": 11.0,
}


# --------------------------------------------------
# INTERNAL RESISTANCE
# --------------------------------------------------

def get_internal_resistance(
    temperature_c,
    soc_pct
):
    """
    Calculate simplified internal resistance.

    Supports both scalar temperatures and
    NumPy temperature grids.

    Returns resistance in Ohms.
    """

    temp_factor = (
        1.0
        + TEMP_RESISTANCE_FACTOR
        * np.abs(temperature_c - REFERENCE_TEMPERATURE)
    )

    # SOC penalty is highest near 0% and 100%.
    soc_normalized = (soc_pct - 50.0) / 50.0

    soc_factor = (
        1.0
        + SOC_RESISTANCE_FACTOR
        * soc_normalized ** 2
    )

    resistance = (
        BASE_INTERNAL_RESISTANCE
        * temp_factor
        * soc_factor
    )

    # FIX: np.maximum supports NumPy arrays.
    return np.maximum(resistance, 0.001)


# --------------------------------------------------
# CHARGING CURRENT
# --------------------------------------------------

def get_charging_current(charging_mode):

    return CHARGING_CURRENTS.get(
        charging_mode,
        CHARGING_CURRENTS["normal"]
    )


# --------------------------------------------------
# HEAT GENERATION
# --------------------------------------------------

def calculate_heat_generation(
    temperature_grid,
    soc_pct,
    charging_mode
):
    """
    Calculate I²R heat generation for every cell.

    Returns a NumPy array containing Watts per cell.
    """

    current = get_charging_current(charging_mode)

    resistance = get_internal_resistance(
        temperature_grid,
        soc_pct
    )

    heat = (current ** 2) * resistance

    return heat


# --------------------------------------------------
# SOC UPDATE
# --------------------------------------------------

def update_soc(
    initial_soc_pct,
    charging_mode,
    elapsed_seconds
):
    """
    Simplified SOC increase during charging.
    """

    CHARGING_CURRENTS = {
    "idle": 0.0,
    "normal": 8.0,
    "fast": 18.0,
    "back_to_back_fast": 20.0,
}

    rate = rates.get(charging_mode, 0.0008)

    soc = initial_soc_pct + rate * elapsed_seconds

    return float(np.clip(soc, 0.0, 100.0))
