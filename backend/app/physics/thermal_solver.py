
"""
TwinGrid - Thermal Solver v1

A simplified 2D thermal-network model for an EV battery pack.

Each cell:
- Generates heat through I²R.
- Exchanges heat with four neighboring cells.
- Loses heat to coolant.
- Exchanges heat with ambient air.
- Can transfer heat through heat-pipe connections.
"""

import numpy as np

from app.physics.battery_model import (
    CELL_HEAT_CAPACITY,
    calculate_heat_generation,
    update_soc,
)


# --------------------------------------------------
# THERMAL CONSTANTS
# --------------------------------------------------

# Neighbor-to-neighbor thermal conductance (W/K)
BASE_CONDUCTANCE = 0.08

# Heat exchange with ambient air (W/K)
AMBIENT_CONDUCTANCE = 0.025

# Coolant heat removal coefficient (W/K)
COOLANT_CONDUCTANCE = 0.10

# Additional heat-pipe conductance (W/K)
HEAT_PIPE_CONDUCTANCE = 0.35

# Conservative maximum numerical timestep (seconds)
MAX_TIMESTEP_SECONDS = 2.0


# --------------------------------------------------
# HELPER: DISTANCE TO COOLING CHANNEL
# --------------------------------------------------

def channel_cooling_map(rows, cols, channel_routing):
    """
    Generate a cooling-strength map.

    Cells close to configured cooling channels
    receive stronger cooling.

    If no routing is supplied, a perimeter cooling
    arrangement is assumed for the prototype.
    """

    cooling_map = np.zeros((rows, cols), dtype=float)

    if channel_routing is None or len(channel_routing) == 0:
        # Default cooling is stronger around the edges.
        for r in range(rows):
            for c in range(cols):

                distance = min(
                    r,
                    c,
                    rows - 1 - r,
                    cols - 1 - c
                )

                cooling_map[r, c] = 1.0 / (1.0 + distance)

        return cooling_map

    channel_positions = [
        (p.row, p.col)
        for p in channel_routing
    ]

    for r in range(rows):
        for c in range(cols):

            distances = [
                abs(r - cr) + abs(c - cc)
                for cr, cc in channel_positions
            ]

            nearest_distance = min(distances)

            cooling_map[r, c] = (
                1.0 / (1.0 + nearest_distance)
            )

    return cooling_map


# --------------------------------------------------
# HELPER: NEIGHBOR CONDUCTION
# --------------------------------------------------

def calculate_neighbor_heat(
    temperature_grid,
    conductance
):
    """
    Calculate net heat transfer for every cell.

    Positive value = cell receives heat.
    Negative value = cell loses heat.

    Boundary cells exchange heat with fewer neighbors.
    """

    rows, cols = temperature_grid.shape

    heat_transfer = np.zeros_like(
        temperature_grid,
        dtype=float
    )

    # Top neighbor
    heat_transfer[1:, :] += (
        temperature_grid[:-1, :]
        - temperature_grid[1:, :]
    ) * conductance

    # Bottom neighbor
    heat_transfer[:-1, :] += (
        temperature_grid[1:, :]
        - temperature_grid[:-1, :]
    ) * conductance

    # Left neighbor
    heat_transfer[:, 1:] += (
        temperature_grid[:, :-1]
        - temperature_grid[:, 1:]
    ) * conductance

    # Right neighbor
    heat_transfer[:, :-1] += (
        temperature_grid[:, 1:]
        - temperature_grid[:, :-1]
    ) * conductance

    return heat_transfer


# --------------------------------------------------
# HELPER: HEAT PIPES
# --------------------------------------------------

def calculate_heat_pipe_transfer(
    temperature_grid,
    heat_pipes
):
    """
    Model heat pipes as additional thermal
    connections between selected grid positions.

    A heat-pipe connection uses two positions:
    source and destination.
    """

    transfer = np.zeros_like(
        temperature_grid,
        dtype=float
    )

    if heat_pipes is None or len(heat_pipes) == 0:
        return transfer

    # Group positions into pairs.
    for i in range(0, len(heat_pipes) - 1, 2):

        first = heat_pipes[i]
        second = heat_pipes[i + 1]

        r1, c1 = first.row, first.col
        r2, c2 = second.row, second.col

        rows, cols = temperature_grid.shape

        if not (
            0 <= r1 < rows
            and 0 <= c1 < cols
            and 0 <= r2 < rows
            and 0 <= c2 < cols
        ):
            continue

        difference = (
            temperature_grid[r2, c2]
            - temperature_grid[r1, c1]
        )

        heat = HEAT_PIPE_CONDUCTANCE * difference

        transfer[r1, c1] += heat
        transfer[r2, c2] -= heat

    return transfer


# --------------------------------------------------
# HELPER: RISK LEVEL
# --------------------------------------------------

def get_risk_level(max_temperature):
    if max_temperature < 45:
        return "low"

    elif max_temperature < 55:
        return "moderate"

    elif max_temperature < 65:
        return "high"

    return "critical"


# --------------------------------------------------
# MAIN THERMAL SOLVER
# --------------------------------------------------

def run_thermal_simulation(geometry, scenario):
    """
    Run the complete thermal simulation.

    Returns:
        {
            "time_min": [...],
            "temperature_grids": [...],
            "max_temp_c": float,
            "mean_temp_c": float,
            "hotspot_cells": [...],
            "risk_level": str
        }
    """

    rows = geometry.rows
    cols = geometry.cols

    duration_seconds = scenario.duration_min * 60.0

    ambient_temp = scenario.ambient_temp_c

    blockage = scenario.cooling_blockage_pct / 100.0

    pump_efficiency = (
        scenario.pump_efficiency_pct / 100.0
    )

    # --------------------------------------------------
    # INITIAL TEMPERATURE GRID
    # --------------------------------------------------

    temperature = np.full(
        (rows, cols),
        ambient_temp,
        dtype=float
    )

    # --------------------------------------------------
    # GEOMETRY EFFECTS
    # --------------------------------------------------

    spacing = max(
        geometry.cell_spacing_mm,
        geometry.limits.min_cell_spacing_mm
    )

    # Greater spacing reduces conduction between cells.
    spacing_factor = np.clip(
        8.0 / spacing,
        0.35,
        1.5
    )

    neighbor_conductance = (
        BASE_CONDUCTANCE * spacing_factor
    )

    # Wider cooling channels improve cooling.
    channel_factor = np.clip(
        geometry.channel_width_mm / 4.0,
        0.5,
        2.0
    )

    cooling_map = channel_cooling_map(
        rows,
        cols,
        geometry.channel_routing
    )

    # --------------------------------------------------
    # COOLANT EFFECT
    # --------------------------------------------------

    effective_cooling = (
        COOLANT_CONDUCTANCE
        * pump_efficiency
        * (1.0 - blockage)
        * channel_factor
    )

    # --------------------------------------------------
    # STABLE TIMESTEP
    # --------------------------------------------------

    maximum_outflow = (
        4.0 * neighbor_conductance
        + AMBIENT_CONDUCTANCE
        + effective_cooling * np.max(cooling_map)
        + 2.0 * HEAT_PIPE_CONDUCTANCE
    )

    stable_timestep = (
        0.20 * CELL_HEAT_CAPACITY
        / max(maximum_outflow, 0.001)
    )

    dt = min(
        MAX_TIMESTEP_SECONDS,
        stable_timestep
    )

    dt = max(dt, 0.05)

    number_of_steps = int(
        np.ceil(duration_seconds / dt)
    )

    # Approximately 60 output frames.
    save_interval = max(
        1,
        number_of_steps // 59
    )

    # --------------------------------------------------
    # SIMULATION ARRAYS
    # --------------------------------------------------

    recorded_times = []
    recorded_grids = []

    initial_soc = scenario.initial_soc_pct

    # --------------------------------------------------
    # MAIN LOOP
    # --------------------------------------------------

    elapsed_seconds = 0.0

    for step in range(number_of_steps):

        current_dt = min(
            dt,
            duration_seconds - elapsed_seconds
        )

        if current_dt <= 0:
            break

        # 1. Update approximate SOC.
        current_soc = update_soc(
            initial_soc,
            scenario.charging_mode,
            elapsed_seconds
        )

        # 2. Heat generated by charging.
        generated_heat = calculate_heat_generation(
            temperature,
            current_soc,
            scenario.charging_mode
        )

        # 3. Heat exchanged with neighboring cells.
        neighbor_heat = calculate_neighbor_heat(
            temperature,
            neighbor_conductance
        )

        # 4. Heat removed by coolant.
        coolant_heat = (
            effective_cooling
            * cooling_map
            * (temperature - ambient_temp)
        )

        # 5. Ambient exchange.
        ambient_heat = (
            AMBIENT_CONDUCTANCE
            * (temperature - ambient_temp)
        )

        # 6. Additional heat-pipe transfer.
        heat_pipe_transfer = (
            calculate_heat_pipe_transfer(
                temperature,
                geometry.heat_pipes
            )
        )

        # 7. Net heat flow.
        net_heat = (
            generated_heat
            + neighbor_heat
            + heat_pipe_transfer
            - coolant_heat
            - ambient_heat
        )

        # 8. Temperature update.
        temperature += (
            net_heat
            * current_dt
            / CELL_HEAT_CAPACITY
        )

        # Numerical safety guard.
        temperature = np.clip(
            temperature,
            ambient_temp - 5.0,
            120.0
        )

        elapsed_seconds += current_dt

        # Save initial and approximately 60 subsequent frames.
        if (
            step % save_interval == 0
            or step == number_of_steps - 1
        ):

            recorded_times.append(
                round(elapsed_seconds / 60.0, 3)
            )

            recorded_grids.append(
                temperature.copy().tolist()
            )

    # --------------------------------------------------
    # FINAL STATISTICS
    # --------------------------------------------------

    final_max = float(np.max(temperature))
    final_mean = float(np.mean(temperature))

    hotspot_threshold = max(
        45.0,
        final_max - 1.0
    )

    hotspot_indices = np.argwhere(
        temperature >= hotspot_threshold
    )

    hotspot_cells = [
        {
            "row": int(position[0]),
            "col": int(position[1]),
            "temperature_c": round(
                float(
                    temperature[
                        position[0],
                        position[1]
                    ]
                ),
                2
            )
        }
        for position in hotspot_indices
    ]

    return {
        "time_min": recorded_times,
        "temperature_grids": recorded_grids,
        "max_temp_c": round(final_max, 2),
        "mean_temp_c": round(final_mean, 2),
        "hotspot_cells": hotspot_cells,
        "risk_level": get_risk_level(final_max),
        "timestep_seconds": round(dt, 4)
    }
