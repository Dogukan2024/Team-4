from opentrons import protocol_api 
metadata = {"protocolName": "Hello OT-2", "apiLevel": "2.26"} 

# Inputs
N_SAMPLES = 1
START_BLUE_UL = 200
ANTIBODY_GREEN_UL = 50
SAMPLE_WELLS = ["A3"]


def run(protocol: protocol_api.ProtocolContext):


    # Deck
    reservoir = protocol.load_labware("nest_12_reservoir_15ml", 2)
    tips_20 = protocol.load_labware("opentrons_96_tiprack_20ul", 9)
    tips_300 = protocol.load_labware("opentrons_96_tiprack_300ul", 6)
    start_tubes = protocol.load_labware("greiner_96_wellplate_323ul", 5)
    mock_tubes = protocol.load_labware("greiner_96_wellplate_323ul", 8)

    GREEN_SOURCE = reservoir["A3"]
    WASTE = protocol.fixed_trash

    # Pipette
    p300 = protocol.load_instrument("p300_multi_gen2", "left", tip_racks=[tips_300])

    # Per-sample sequence
    for i in range(N_SAMPLES):
        sample = mock_tubes[SAMPLE_WELLS[i]]

        # Remove blue
        p300.pick_up_tip()
        p300.aspirate(START_BLUE_UL, sample.bottom(1))
        p300.dispense(START_BLUE_UL, WASTE)
        p300.drop_tip()

        # Add green
        p300.pick_up_tip()
        p300.aspirate(ANTIBODY_GREEN_UL, GREEN_SOURCE)
        p300.dispense(ANTIBODY_GREEN_UL, sample.bottom(1))
        p300.drop_tip()

        # Mix
        p300.pick_up_tip()
        p300.mix(5, 40, sample)
        p300.drop_tip()
