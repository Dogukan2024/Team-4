"""
Day 2 - real-reagent CUT&Tag binding, tagmentation and SPRI cleanup.
High-level pseudo-code: CUTnTag_OT2_pseudocode.pdf
"""

from opentrons import protocol_api

metadata = {
    "protocolName": "CUT&Tag Day 2 | real reagents | OT-2 magnet",
    "apiLevel": "2.26",
}


def run(protocol: protocol_api.ProtocolContext):
    # INIT - deck, reagents, instruments, PCR plate
    reagents = protocol.load_labware("nest_12_reservoir_15ml", 2)
    tips20 = protocol.load_labware("opentrons_96_tiprack_20ul", 9)
    tips300 = [protocol.load_labware("opentrons_96_tiprack_300ul", s)
               for s in (6, 1, 3)]
    pcr = protocol.load_labware("opentrons_96_wellplate_200ul_pcr_full_skirt", 5)
    mag = protocol.load_module("magnetic module gen2", 7)
    work = mag.load_labware("greiner_96_wellplate_323ul")

    DIG300 = reagents["A1"]
    DIGWASH = reagents["A2"]
    GUHCL = reagents["A3"]
    SPRI = reagents["A4"]
    ETHANOL = reagents["A5"]
    WATER = reagents["A6"]
    PTAN5_MIX = reagents["A7"]
    TAG = reagents["A8"]
    WASTE = reagents["A9"]

    p20 = protocol.load_instrument("p20_multi_gen2", "right", tip_racks=[tips20])
    p300 = protocol.load_instrument("p300_multi_gen2", "left", tip_racks=tips300)
    for pip, rates in ((p20, (10, 15, 30)), (p300, (30, 60, 100))):
        pip.flow_rate.aspirate, pip.flow_rate.dispense, pip.flow_rate.blow_out = rates

    def source_mix_volume(pip, stock):
        if pip is p20:
            return 8
        return 100 if stock == SPRI else 50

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

    # WASH_BIND_PATN5 - checklist 28-35
    capture(1)
    remove_supernatant(190, w)
    release()
    add(200, DIGWASH, w)
    mix(150, w)
    capture(1)
    remove_supernatant(190, w)
    release()
    add(50, PTAN5_MIX, w)
    mix(30, w)
    # PAUSE_36 - rotate 30 min at room temperature
    protocol.pause("Procedure 36: rotate 30 min at room temperature; resume when done.")

    # WASH_TAGMENT - checklist 37-46
    capture(2)
    remove_supernatant(190, w)
    release()
    for _ in (1, 2, 3):
        add(200, DIG300, w)
        mix(150, w)
        # PAUSE_41 - rotate 5 min, return to magnet (each wash)
        protocol.pause("Procedure 41: rotate 5 min, return to magnet; resume when done.")
        capture(2)
        remove_supernatant(190, w)
        release()

    # TAGMENT - checklist 47-48
    add(25, TAG, w)
    mix(20, w)
    # PAUSE_48 - thermomixer 37 C for 30 min
    protocol.pause("Procedure 48: thermomixer 37 C for 30 min; warm GuHCl/EDTA and SPRI beads; resume.")

    # SPRI_CLEANUP - checklist 49-60
    add(25, GUHCL, w)
    mix(20, w)
    protocol.delay(minutes=2)
    add(100, SPRI, w)
    mix(100, w)
    protocol.delay(minutes=5)
    capture(2)
    remove_supernatant(140, w)
    for _ in (1, 2):
        add(200, ETHANOL, w, height=w.bottom(5))
        remove_supernatant(200, w)
    protocol.delay(minutes=3)
    remove_supernatant(10, w)
    release()
    add(18, WATER, w)
    mix(10, w)
    protocol.delay(minutes=5)
    capture(2)
    if p20.has_tip:
        p20.drop_tip()
    p20.pick_up_tip()
    p20.aspirate(16, w.bottom(5))
    p20.dispense(16, pcr["A1"].bottom(1))
    p20.blow_out(pcr["A1"].top(-2))
    p20.drop_tip()
    release()
