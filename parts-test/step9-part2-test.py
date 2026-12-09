from opentrons import protocol_api
metadata = {"protocolName": "CUT&Tag Step 9 - dye only (part 2)", "apiLevel": "2.26"}

N_SAMPLES = 1
SAMPLE_WELLS = ["A8"]
OUTPUT_WELLS = ["A8"]
START_GREEN_UL = 25
GREEN_UL = 25
RED_UL = 100
WASH_UL = 200
ELUTION_UL = 18
TRANSFER_UL = 16


def run(protocol: protocol_api.ProtocolContext):
    # Deck
    reservoir = protocol.load_labware("nest_12_reservoir_15ml", 2)
    tips_20 = protocol.load_labware("opentrons_96_tiprack_20ul", 9)
    tips_300 = protocol.load_labware("opentrons_96_tiprack_300ul", 6)
    start_tubes = protocol.load_labware("greiner_96_wellplate_323ul", 5)
    mock_tubes = protocol.load_labware("greiner_96_wellplate_323ul", 8)

    GREEN_SOURCE = reservoir["A3"]
    RED_SOURCE = reservoir["A2"]
    WASH_SOURCE = reservoir["A4"]
    ELUTION_SOURCE = reservoir["A4"]
    WASTE = protocol.fixed_trash

    # Pipettes
    p20 = protocol.load_instrument("p20_multi_gen2", "right", tip_racks=[tips_20])
    p300 = protocol.load_instrument("p300_multi_gen2", "left", tip_racks=[tips_300])
    p20.pick_up_tip()
    p300.pick_up_tip()

    # Per-sample sequence
    for i in range(N_SAMPLES):
        sample = start_tubes[SAMPLE_WELLS[i]]
        output = mock_tubes[OUTPUT_WELLS[i]]

        # Ethanol washes
        for _ in range(2):
            p300.aspirate(WASH_UL, WASH_SOURCE)
            p300.dispense(WASH_UL, sample.bottom(1))
            p300.move_to(sample.bottom(5))
            protocol.delay(seconds=1)
            p300.aspirate(WASH_UL, sample.bottom(1))
            p300.dispense(WASH_UL, WASTE)
            p300.drop_tip()
            p300.pick_up_tip()

        # Mock air-dry
        #protocol.delay(minutes=3)

        # Elution
        p20.aspirate(ELUTION_UL, GREEN_SOURCE)
        p20.dispense(ELUTION_UL, sample.bottom(1))
        p20.blow_out(WASTE)
        p20.mix(3, 8, sample)
        #protocol.delay(minutes=5)
        p20.aspirate(TRANSFER_UL, sample.bottom(1))
        p20.dispense(TRANSFER_UL, output.bottom(1))
        # Mock separation and eluate transfer
        #protocol.delay(minutes=2)
