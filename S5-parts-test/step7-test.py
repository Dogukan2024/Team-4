from opentrons import protocol_api
metadata = {"protocolName": "CUT&Tag Step 7 - dye only", "apiLevel": "2.26"}

N_SAMPLES = 1
SAMPLE_WELLS = ["A4"]
START_GREEN_UL = 50
WASH_WATER_UL = 200
PATN5_BLUE_UL = 50


def run(protocol: protocol_api.ProtocolContext):
    # Deck
    reservoir = protocol.load_labware("nest_12_reservoir_15ml", 2)
    tips_20 = protocol.load_labware("opentrons_96_tiprack_20ul", 9)
    tips_300 = protocol.load_labware("opentrons_96_tiprack_300ul", 6)
    start_tubes = protocol.load_labware("greiner_96_wellplate_323ul", 5)
    mock_tubes = protocol.load_labware("greiner_96_wellplate_323ul", 8)

    WATER_SOURCE = reservoir ["A4"]
    BLUE_SOURCE = reservoir ["A2"]
    WASTE = protocol.fixed_trash

    # Pipette
    p300 = protocol.load_instrument("p300_multi_gen2", "left", tip_racks=[tips_300])
    p300.pick_up_tip()

    # Per-sample sequence
    for i in range(N_SAMPLES):
        sample = mock_tubes[SAMPLE_WELLS[i]]

        # Remove green
        p300.aspirate(START_GREEN_UL, sample.bottom(1))
        p300.dispense(START_GREEN_UL, WASTE)
        p300.drop_tip()
        p300.pick_up_tip()

        # Add water
        p300.aspirate(WASH_WATER_UL, WATER_SOURCE)
        p300.dispense(WASH_WATER_UL, sample.bottom(2))

        # Remove wash
        p300.aspirate(WASH_WATER_UL, sample.bottom(1))
        p300.dispense(WASH_WATER_UL, WASTE)
        p300.drop_tip()
        p300.pick_up_tip()

        # Add blue
        p300.aspirate(PATN5_BLUE_UL, BLUE_SOURCE)
        p300.dispense(PATN5_BLUE_UL, sample.bottom(2))
        p300.blow_out(WASTE)
        # p300.drop_tip()
        # p300.pick_up_tip()

        # Mix
        p300.mix(5, 40, sample)
