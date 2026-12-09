from opentrons import protocol_api
metadata = {"protocolName": "CUT&Tag Step 8 - dye only", "apiLevel": "2.26"}

N_SAMPLES = 1
SAMPLE_WELLS = ["A5"]
START_BLUE_UL = 50
WASH_WATER_UL = 200
N_WASHES = 3
TAG_GREEN_UL = 25


def run(protocol: protocol_api.ProtocolContext):
    # Deck
    reservoir = protocol.load_labware("nest_12_reservoir_15ml", 2)
    tips_20 = protocol.load_labware("opentrons_96_tiprack_20ul", 9)
    tips_300 = protocol.load_labware("opentrons_96_tiprack_300ul", 6)
    start_tubes = protocol.load_labware("greiner_96_wellplate_323ul", 5)
    mock_tubes = protocol.load_labware("greiner_96_wellplate_323ul", 8)

    WASH_SOURCE = reservoir["A4"]
    TAG_SOURCE = reservoir["A3"]
    WASTE = protocol.fixed_trash

    # Pipettes
    p20 = protocol.load_instrument("p20_multi_gen2", "right", tip_racks=[tips_20])
    p300 = protocol.load_instrument("p300_multi_gen2", "left", tip_racks=[tips_300])
    p20.pick_up_tip()
    p300.pick_up_tip()

    # Per-sample sequence
    for i in range(N_SAMPLES):
        sample = mock_tubes[SAMPLE_WELLS[i]]

        # Remove blue
        p300.aspirate(START_BLUE_UL, sample.bottom(1))
        p300.dispense(START_BLUE_UL, WASTE)
        p300.drop_tip()
        p300.pick_up_tip()

        # Wash cycles
        for _ in range(N_WASHES):
            p300.aspirate(WASH_WATER_UL, WASH_SOURCE)
            p300.dispense(WASH_WATER_UL, sample.bottom(1))
            # p300.drop_tip()
            # p300.pick_up_tip()

            p300.aspirate(WASH_WATER_UL, sample.bottom(1))
            p300.dispense(WASH_WATER_UL, WASTE)
            p300.blow_out(WASTE)
            # p300.drop_tip()
            # p300.pick_up_tip()

        # Add tag buffer
        for _ in range(2):
            p20.aspirate(TAG_GREEN_UL / 2, TAG_SOURCE)
            p20.dispense(TAG_GREEN_UL / 2, sample.bottom(1))
        # p20.drop_tip()
        # p20.pick_up_tip()
