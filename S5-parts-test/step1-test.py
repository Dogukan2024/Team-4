from opentrons import protocol_api 
from opentrons import protocol_api 
metadata = {"protocolName": "Hello OT-2", "apiLevel": "2.26"} 

N_SAMPLES = 1
START_WELLS = ["A1"]
MOCK_WELLS = ["A1"]


def run(protocol: protocol_api.ProtocolContext):
    # Deck
    dye_reservoir = protocol.load_labware("nest_12_reservoir_15ml", 2)
    tips_20 = protocol.load_labware("opentrons_96_tiprack_20ul", 9)
    tips_300 = protocol.load_labware("opentrons_96_tiprack_300ul", 6)
    start_tubes = protocol.load_labware("greiner_96_wellplate_323ul", 5)
    mock_tubes = protocol.load_labware("greiner_96_wellplate_323ul", 8)

    GREEN_SOURCE = dye_reservoir["A3"]
    BLUE_SOURCE = dye_reservoir["A2"]
    WASTE = protocol.fixed_trash

    # Pipettes
    p20 = protocol.load_instrument("p20_multi_gen2", "right", tip_racks=[tips_20])
    p300 = protocol.load_instrument("p300_multi_gen2", "left", tip_racks=[tips_300])
    p20.pick_up_tip()
    p300.pick_up_tip()

    # Per-sample sequence
    for i in range(N_SAMPLES):
        start_well = start_tubes[START_WELLS[i]]
        mock_well = mock_tubes[MOCK_WELLS[i]]

        # Initial dilution
        p20.aspirate(10, GREEN_SOURCE)
        p20.dispense(10, start_well.bottom(1.4))
        # p20.drop_tip()
        # p20.pick_up_tip()

        p300.aspirate(190, BLUE_SOURCE)
        p300.dispense(190, start_well.bottom(1.5))
        p300.mix(5, 100, start_well.bottom(1.5))

        # Mock capture and first removal
        p300.aspirate(200, start_well.bottom(1.5))
        p300.dispense(200, mock_well.bottom(1.1))
        p300.aspirate(200, mock_well.bottom(1.1))
        p300.dispense(200, WASTE)
        p300.blow_out() 
        p300.drop_tip()
        p300.pick_up_tip()

        # Blue wash and second removal
        p300.aspirate(200, BLUE_SOURCE)
        p300.dispense(200, mock_well.bottom(1.1))
        p300.mix(5, 100, mock_well.bottom(1.5))
        p300.aspirate(200, mock_well.bottom(1.1))
        p300.dispense(200, WASTE)
        p300.blow_out()
        p20.drop_tip()
        p20.pick_up_tip()
        p20.aspirate(10, BLUE_SOURCE)
        p20.dispense(10, mock_well.bottom(1.4))
        p20.mix(5, 8, mock_well.bottom(1.5))
        p300.drop_tip()
