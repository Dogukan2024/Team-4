from opentrons import protocol_api 
metadata = {"protocolName": "Hello OT-2", "apiLevel": "2.26"} 

# Inputs
N_SAMPLES = 1
TARGET_CELLS_PER_SAMPLE = 10000
CELL_STOCK_CONC_CELLS_PER_ML = 100000
BLUE_UL = 10
FINAL_UL = 200
SAMPLE_WELLS = ["A2"]

P20_MIN, P20_MAX = 2, 20
P300_MIN, P300_MAX = 30, 300


def run(protocol: protocol_api.ProtocolContext):
    # Volumes and checks
    if CELL_STOCK_CONC_CELLS_PER_ML is None or CELL_STOCK_CONC_CELLS_PER_ML <= 0:
        raise ValueError("Set CELL_STOCK_CONC_CELLS_PER_ML before running")
    if N_SAMPLES <= 0 or N_SAMPLES > len(SAMPLE_WELLS):
        raise ValueError("N_SAMPLES must be positive and fit SAMPLE_WELLS")

    green_ul = TARGET_CELLS_PER_SAMPLE * 1000 / CELL_STOCK_CONC_CELLS_PER_ML
    water_ul = FINAL_UL - BLUE_UL - green_ul
    if green_ul <= 0 or green_ul > 190 or water_ul < 0:
        raise ValueError("Calculated green/water volumes are invalid")

    # Deck
    dye_reservoir = protocol.load_labware("nest_12_reservoir_15ml", 2)
    tips_20 = protocol.load_labware("opentrons_96_tiprack_20ul", 9)
    tips_300 = protocol.load_labware("opentrons_96_tiprack_300ul", 6)
    start_tubes = protocol.load_labware("greiner_96_wellplate_323ul", 5)
    mock_tubes = protocol.load_labware("greiner_96_wellplate_323ul", 8)

    BLUE_SOURCE = dye_reservoir["A2"]
    GREEN_SOURCE = dye_reservoir["A3"]
    WATER_SOURCE = dye_reservoir["A4"]

    # Pipettes
    p20 = protocol.load_instrument("p20_multi_gen2", "right", tip_racks=[tips_20])
    p300 = protocol.load_instrument("p300_multi_gen2", "left", tip_racks=[tips_300])

    def pipette_for(volume):
        if P20_MIN <= volume <= P20_MAX:
            return p20
        if P300_MIN <= volume <= P300_MAX:
            return p300
        raise ValueError(f"Volume {volume} uL cannot be pipetted with these pipettes")

    pipette_for(BLUE_UL)
    pipette_for(green_ul)
    if water_ul > 0:
        pipette_for(water_ul)

    # Per-sample sequence
    for i in range(N_SAMPLES):
        sample = mock_tubes[SAMPLE_WELLS[i]]

        # Blue
        pipette = pipette_for(BLUE_UL)
        pipette.pick_up_tip()
        pipette.aspirate(BLUE_UL, BLUE_SOURCE)
        pipette.dispense(BLUE_UL, sample.bottom(1))
        pipette.drop_tip()

        # Green
        pipette = pipette_for(green_ul)
        pipette.pick_up_tip()
        pipette.aspirate(green_ul, GREEN_SOURCE)
        pipette.dispense(green_ul, sample.bottom(1))
        pipette.drop_tip()

        # Water
        if water_ul > 0:
            pipette = pipette_for(water_ul)
            pipette.pick_up_tip()
            pipette.aspirate(water_ul, WATER_SOURCE)
            pipette.dispense(water_ul, sample.bottom(1))

        # Mix
        p300.mix(5, 50, sample)
        p300.drop_tip()
