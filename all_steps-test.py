
from opentrons import protocol_api

metadata = {
    "protocolName": "CUT&Tag steps 1-9 | independent dye tests | OT-2 magnet",
    "apiLevel": "2.26",
}

RUN_TIMED_WAITS = False  # Set False only for a quick transfer test.
TARGET_CELLS_PER_SAMPLE = 20000  # Nominal teaching input; no real cells.
CELL_STOCK_CONC_CELLS_PER_ML = 1000000  # Assumed GREEN dye equivalent, editable.

# Each pair is (magnetic-module WORK column, separate RESULT-plate column).
COLUMNS = {"step1": 1, "step3": 2, "step5": 3, "step7": 4,
           "step8": 5, "step9a": 6, "step9b": 7}


def run(protocol: protocol_api.ProtocolContext):
    cell_ul = TARGET_CELLS_PER_SAMPLE * 1000 / CELL_STOCK_CONC_CELLS_PER_ML
    water_ul = 200 - 10 - cell_ul
    if not (20 <= cell_ul <= 190 and water_ul >= 0):
        raise ValueError("Choose concentration yielding 20-190 uL GREEN for step 3")
    if 0 < water_ul < 20:
        raise ValueError("Step 3 water must be 0 or at least 20 uL for P300")

    source = protocol.load_labware("nest_12_reservoir_15ml", 2)
    tips20 = protocol.load_labware("opentrons_96_tiprack_20ul", 9)
    tips300 = [protocol.load_labware("opentrons_96_tiprack_300ul", slot)for slot in (6, 1, 3, 4)]
    result = protocol.load_labware("greiner_96_wellplate_323ul", 5)
    mag = protocol.load_module("magnetic module gen2", 7)
    work = mag.load_labware("greiner_96_wellplate_323ul")
    p20 = protocol.load_instrument("p20_multi_gen2", "right", tip_racks=[tips20])
    p300 = protocol.load_instrument("p300_multi_gen2", "left", tip_racks=tips300)

    RED, GREEN, WATER = source["A2"], source["A3"], source["A4"]
    waste = source["A11"]
    

    def wait(minutes, label):
        if RUN_TIMED_WAITS:
            protocol.delay(minutes=minutes, msg=label)
        else:
            protocol.comment("TEST MODE: skipped %s min: %s" % (minutes, label))

    def engage_and_wait(volume_ul):
        mag.engage(height_from_base=1)  # Use the plate's labware-defined GEN2 engagement height.
        wait(5 if volume_ul <= 50 else 7, "GEN2 magnetic capture")

    def add(vol, stock, well):
        """Fresh tips per addition. No used tip goes back into a stock trough."""
        pip = p20 if vol <= 20 else p300
        pip.transfer(vol, stock, well, new_tip="always")

    def remove(vol, well, destination):
        """One fresh P300 tip per full-volume removal to liquid waste."""
        p300.transfer(vol, well.bottom(1), destination.top(), new_tip="always")

    def mix(vol, well, strokes=3):
        pip = p20 if vol < 20 else p300
        pip.pick_up_tip()
        pip.mix(strokes, vol, well)
        pip.drop_tip()

    def snapshot(stage, vol):
        """Move this stage's entire NOMINAL final liquid to its own result column."""
        c = COLUMNS[stage]
        pip = p20 if vol <= 20 else p300
        pip.transfer(vol, work[f"A{c}"].bottom(1),
                     result[f"A{c}"], new_tip="always")
        protocol.comment("RESULT column %d: %s, nominal %s uL per well" % (c, stage, vol))

    mag.disengage()

    # STEP 1 (result A1:H1): ConA GREEN 10 + binding RED 190;
    # magnetic separations with full dye removal; RED wash 200; final RED 10.
    w = work["A1"]
    add(190, RED, w)
    add(10, GREEN, w)
    mix(150, w)
    engage_and_wait(200)
    remove(200, w, waste)
    mag.disengage()
    add(200, RED, w)
    mix(150, w)
    engage_and_wait(200)
    remove(200, w, waste)
    mag.disengage()
    add(10, RED, w)
    mix(7, w)
    snapshot("step1", 10)
    # External storage on ice, if actually required: operator performs it.
    # protocol.pause("Move material to ice outside the OT-2, then resume.")

    # STEP 2 outside robot: cell preparation/counting. GREEN source represents
    # the already prepared cell aliquot; no real cells are loaded.
    # protocol.pause("Prepare/count cells outside robot; load GREEN stock.")

    # STEP 3 (result A1:H2): fresh RED 10 + calculated GREEN + WATER to 200.
    w = work["A2"]
    add(10, RED, w)
    add(cell_ul, GREEN, w)
    if water_ul:
        add(water_ul, WATER, w)
    mix(150, w)
    wait(10, "Step 3 room-temperature cell/bead binding; mixing substitutes rotation")
    snapshot("step3", 200)

    # STEP 4 outside robot: primary antibody mix is supplied as GREEN stock.
    # protocol.pause("Prepare primary antibody mixture outside robot.")

    # STEP 5 (result A1:H3): INDEPENDENT 200 RED input, separate, remove,
    # and add 50 GREEN antibody stand-in. No negative control.
    w = work["A3"]
    add(200, RED, w)
    engage_and_wait(200)
    remove(200, w, waste)
    mag.disengage()
    add(50, GREEN, w)
    mix(30, w)
    # 4 C overnight requires external equipment. Not performed in quick run.
    # protocol.pause("Remove plate for overnight 4 C incubation; return it and resume.")
    snapshot("step5", 50)

    # STEP 6 outside robot: pA-Tn5 mix is supplied as RED stock.
    # protocol.pause("Prepare diluted pA-Tn5 mixture outside robot; load RED stock.")

    # STEP 7 (result A1:H4): INDEPENDENT 50 GREEN starting liquid;
    # remove, wash once with 200 WATER, then 50 RED pA-Tn5 analogue.
    w = work["A4"]
    add(50, GREEN, w)
    engage_and_wait(50)
    remove(50, w, waste)
    mag.disengage()
    add(200, WATER, w)
    mix(150, w)
    engage_and_wait(200)
    remove(200, w, waste)
    mag.disengage()
    add(50, RED, w)
    mix(30, w)
    wait(30, "Step 7 room-temperature incubation; pipette mixing substitutes rotation")
    snapshot("step7", 50)

    # STEP 8 (result A1:H5): INDEPENDENT 50 RED input; THREE 200 WATER
    # washes with 5 min ambient waits; then 25 GREEN tag-buffer analogue.
    w = work["A5"]
    add(50, RED, w)
    engage_and_wait(50)
    remove(50, w, waste)
    mag.disengage()
    for wash_number in (1, 2, 3):
        add(200, WATER, w)
        mix(150, w)
        wait(5, "Step 8 wash %d ambient incubation" % wash_number)
        engage_and_wait(200)
        remove(200, w, waste)
        mag.disengage()
    add(25, GREEN, w)
    mix(20, w)
    # Tagmentation at 37 C for 30 minutes: external equipment, NOT done here.
    # protocol.pause("Take plate to 37 C for 30 min, return it, then resume.")
    snapshot("step8", 25)

    # STEP 9A (result A1:H6): INDEPENDENT GREEN 25 (tag output) + RED 25
    # (guanidine analogue) + GREEN 100 (SPRI analogue) = 150 colored uL.
    # GREEN represents two different real inputs solely because only 2 dyes
    # exist; the result checks total volumes/colors, NOT reagent identity.
    w = work["A6"]
    add(25, GREEN, w)
    add(25, RED, w)
    mix(30, w)
    wait(2, "Step 9 guanidine ambient incubation")
    add(100, GREEN, w)
    mix(100, w)
    wait(5, "Step 9 SPRI ambient incubation")
    engage_and_wait(150)
    mag.disengage()
    snapshot("step9a", 150)  # Capture mixture before washing/removal.

    # STEP 9B (result A1:H7): INDEPENDENT 150 GREEN represents the mixture
    # at the wash boundary; it is NOT transferred from step 9A. Without real
    # beads the entire GREEN input goes to waste upon the first removal.
    w = work["A7"]
    add(150, GREEN, w)
    engage_and_wait(150)
    remove(150, w, waste)
    # During ethanol-like washes the magnet remains engaged (no mixing).
    for _ in (1, 2):
        add(200, WATER, w)
        remove(200, w, waste)
    wait(3, "Step 9 air-dry analogue; verify residual water manually")
    mag.disengage()
    add(18, WATER, w)
    mix(10, w)
    wait(5, "Step 9 elution ambient incubation")
    engage_and_wait(18)
    snapshot("step9b", 16)  # Nominally 2 uL WATER remains in work well.
    mag.disengage()
    protocol.comment("Done: seven independent test results, RESULT columns 1-7.")