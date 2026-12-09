"""
Day 1 - real-reagent CUT&Tag preparation.
High-level pseudo-code: CUTnTag_OT2_pseudocode.pdf
"""

from opentrons import protocol_api

metadata = {
    "protocolName": "CUT&Tag Day 1 | real reagents | OT-2 magnet",
    "apiLevel": "2.26",
}

TARGET_CELLS_PER_SAMPLE = 20000
CELL_STOCK_CONC_CELLS_PER_ML = 1000000


def run(protocol: protocol_api.ProtocolContext):
    cell_ul = TARGET_CELLS_PER_SAMPLE * 1000 / CELL_STOCK_CONC_CELLS_PER_ML
    wash_ul = 200 - 10 - cell_ul
    if not (20 <= cell_ul <= 190 and wash_ul >= 0):
        raise ValueError("Cell aliquot must be 20-190 uL for the multichannel P20")
    if 0 < wash_ul < 20:
        raise ValueError("Step 3 wash buffer must be 0 or at least 20 uL")

    # INIT - deck, reagents, instruments
    reagents = protocol.load_labware("nest_12_reservoir_15ml", 2)
    tips20 = protocol.load_labware("opentrons_96_tiprack_20ul", 9)
    tips300 = [protocol.load_labware("opentrons_96_tiprack_300ul", 6)]
    mag = protocol.load_module("magnetic module gen2", 7)
    work = mag.load_labware("greiner_96_wellplate_323ul")

    CONA = reagents["A1"]
    BINDING = reagents["A2"]
    WASH = reagents["A3"]
    CELLS = reagents["A4"]
    ANTIBODY_MIX = reagents["A5"]
    WASTE = reagents["A6"]

    p20 = protocol.load_instrument("p20_multi_gen2", "right", tip_racks=[tips20])
    p300 = protocol.load_instrument("p300_multi_gen2", "left", tip_racks=tips300)
    for pip, rates in ((p20, (10, 15, 30)), (p300, (30, 60, 100))):
        pip.flow_rate.aspirate, pip.flow_rate.dispense, pip.flow_rate.blow_out = rates

    def source_mix_volume(pip, stock):
        if pip is p20:
            return 8
        return 100 if stock in (CONA, CELLS) else 50

    def take(pip, stock, well, vol, height=None):
        if pip.has_tip:
            pip.drop_tip()
        pip.pick_up_tip()
        pip.mix(3, source_mix_volume(pip, stock), stock)
        pip.aspirate(vol, stock.bottom(2))
        pip.dispense(vol, height or well.bottom(1))
        pip.blow_out(well.top(-2))
        pip.drop_tip()

    def add(vol, stock, well, height=None):
        pip = p20 if vol <= 20 else p300
        limit = 20 if pip is p20 else 300
        while vol > 0:
            chunk = min(vol, limit)
            take(pip, stock, well, chunk, height)
            vol -= chunk

    def mix(vol, well, strokes=3):
        pip = p20 if vol < 20 else p300
        if pip.has_tip:
            pip.drop_tip()
        pip.pick_up_tip()
        pip.mix(strokes, vol, well)
        pip.drop_tip()

    def capture(minutes):
        mag.engage(height_from_base=1)
        protocol.delay(minutes=minutes)

    def release():
        mag.disengage()

    def remove_supernatant(vol, well):
        if p300.has_tip:
            p300.drop_tip()
        p300.pick_up_tip()
        p300.aspirate(vol, well.bottom(5))
        p300.dispense(vol, WASTE.top(-2))
        p300.blow_out(WASTE.top(-2))
        p300.drop_tip()

    release()
    w = work["A1"]

    # PREP_CONA_BEADS - checklist 1-9
    add(190, BINDING, w)
    add(10, CONA, w)
    mix(150, w)
    capture(1)
    remove_supernatant(190, w)
    release()
    add(200, BINDING, w)
    mix(150, w)
    capture(1)
    remove_supernatant(190, w)
    release()
    add(10, BINDING, w)
    mix(7, w)

    # BIND_CELLS - checklist 16-18
    add(cell_ul, CELLS, w)
    add(wash_ul, WASH, w)
    mix(150, w)
    # PAUSE_19 - rotate 10 min at room temperature
    protocol.pause("Procedure 19: rotate 10 min at room temperature; resume when done.")

    # BIND_ANTIBODY - checklist 21-25
    capture(1)
    remove_supernatant(190, w)
    release()
    add(50, ANTIBODY_MIX, w)
    mix(30, w)
    # END_DAY1 - procedure 26, overnight 4 C rotation outside the robot
    protocol.comment("Procedure 26: overnight 4 C rotation is performed outside the robot.")
