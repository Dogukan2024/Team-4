# READ ME – Team 4 - CUT&Tag

**Authors:** Dogukan, Isabella, Manas

## Overview

This code automates the CUT&Tag protocol used by Dr Leung to profile where proteins bind DNA (see Fig. 1). It runs on an Opentrons and covers: ConA bead preparation and cell binding, antibody and pA-Tn5 binding, tagmentation and SPRI-bead DNA extraction. It expects that the harvesting and counting cells, making of the antibody and pA-Tn5 mixes, PCR and qPCR steps are done manually. Dr Leung usually processes 16–32 samples per experiment when this protocol is performed by hand, compared to which, this automated protocol can handle up to 96 per run.

![Fig. 1. Schematic of the CUT&Tag protocol.](images/fig1_cut_and_tag_schematic.png)

**Fig. 1. Schematic of the CUT&Tag protocol.**

## Files

* `ture-run/combined_opt_day1.py` — the whole protocol for the actual experiment, only day 1
* `ture-run/combined_opt_day2.py` — the whole protocol for the actual experiment, only day 2
* `Team 4 Pseudocode.pdf` — a step-by-step description of the protocol
* `all_steps-test.py` — full-protocol test script
* `parts-test/step1-test.py` — the test protocol for step one
* `parts-test/step3-test.py` — the test protocol for step three
* `parts-test/step5-test.py` — the test protocol for step five
* `parts-test/step7-test.py` — the test protocol for step seven
* `parts-test/step8-test.py` — the test protocol for step eight
* `parts-test/step9-part1-test.py` — the test protocol for step nine (part 1)
* `parts-test/step9-part2-test.py` — the test protocol for step nine (part 2)

## Required Reagents

* **BindingBuffer** (400 µL per sample)
* **ConASlurry** (10 µL per sample)
* **Cells** (`CalculatedCellAliquot` µL per sample)
* **WashBuffer** (`190 - CalculatedCellAliquot` µL per sample)
* **AntibodyMix** (50 µL per sample)
* **Dig300Buffer** (600 µL per sample)
* **DigWashBuffer** (200 µL per sample)
* **PATMix** (50 µL per sample)
* **TagBuffer** (25 µL per sample)
* **Guanidine** (25 µL per sample)
* **BeadSuspension** (100 µL per sample)
* **Ethanol** (400 µL per sample)
* **Water** (18 µL per sample)

### Volume Required Based on Common Number of Samples

**Fig. 2. Volume of reagents (µL) required based on number of samples.** Note: the reservoir can only contain 15 mL in each section and 10% extra should be loaded to allow for liquid the tips can't reach.

| No of samples | 16 | 32 | 48 | 64 | 80 | 96 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **BindingBuffer** | 6400 | 12800 | *19200* | *25600* | *32000* | *38400* |
| **ConASlurry** | 160 | 320 | 480 | 640 | 800 | 960 |
| **AntibodyMix** | 800 | 1600 | 2400 | 3200 | 4000 | 4800 |
| **Dig300Buffer** | 9600 | *19200* | *28800* | *38400* | *48000* | *57600* |
| **DigWashBuffer** | 3200 | 6400 | 9600 | 12800 | *16000* | *19200* |
| **PATMix** | 800 | 1600 | 2400 | 3200 | 4000 | 4800 |
| **TagBuffer** | 400 | 800 | 1200 | 1600 | 2000 | 2400 |
| **Guanidine** | 400 | 800 | 1200 | 1600 | 2000 | 2400 |
| **BeadSuspension** | 1600 | 3200 | 4800 | 6400 | 8000 | 9600 |
| **Ethanol** | 6400 | 12800 | *19200* | *25600* | *32000* | *38400* |
| **Water** | 288 | 576 | 864 | 1152 | 1440 | 1728 |

## Initial Labware Set-Up

* **Left pipette:** P300 Multi channel
* **Right pipette:** P20 Multi channel

1. Reservoir with 12 sections
2. Magnetic module
3. 2x V bottom 96 well plate
4. Reservoir with 12 sections
5. Liquid waste
6. $4 \times 300\ \mu\text{L}$ tip rack
7. 1x 20 µL tip rack
8. Trash

For example, for 96 samples, the Reservoirs should be set up as follows:

* **Day 1, Reservoir 1:** Binding Buffer (15 mL), Binding Buffer (15 mL), Binding Buffer (12 mL), Wash Buffer (15 mL), Wash Buffer (4 mL), Con A Slurry (1.1 mL), Cells (1.5 mL), Antibody Mix (5.5 mL)
* **Day 2, Reservoir 1:** Dig 300 Buffer (15 mL), Dig 300 Buffer (15 mL), Dig 300 Buffer (15 mL), Dig 300 Buffer (15 mL), Dig 300 Buffer (5 mL), DigWashBuffer (15 mL), DigWashBuffer (6 mL), pAT Mix (5.5 mL), Tag Buffer (3 mL), Guanidine (3 mL), Bead Suspension (11 mL), Ethanol (15 mL)
* **Day 2, Reservoir 2:** Ethanol (15 mL), Ethanol (12 mL), Water (2 mL)

This would use 1,056 of the 300 µL tips and 864 of the 20 µL tips.

## Information Required to Run Code

* Number of samples
* Cell count

## How to Run It

1. Choose Day 1 or Day 2
2. Enter the cell concentration if using Day 1 script
3. Based on number of samples, change the `w` variable's columns, and adjust the number of tips accordingly
4. Upload the protocol to the Opentrons App.
5. Run Labware Position Check.
6. Complete the manual steps after pauses i.e. the $4^{\circ}\text{C}$ rotator overnight, the thermomixer, and tip refills.

## Protocol Overview

The protocol runs as two scripts, one per day. The full step-by-step logic is in `Team 4 Pseudocode.pdf`; this section shows what each run does and when you need to step in.

### Day 1 — `ture-run/combined_opt_day1.py`

* **Step 1 - Prepare ConA beads:** the robot adds ConA slurry and binding buffer, does two magnet washes, then resuspends the beads in 10 µL.
* **Step 3 - Bind cells to beads:** the robot works out the cell volume from your cell count, adds cells and wash buffer, then mixes. At the pause, rotate the plate for 10 min at room temperature, then return it and resume.
* **Step 5 - Bind primary antibody:** the robot removes the supernatant, adds 50 µL antibody mix, then mixes. When the run ends, rotate the plate overnight at $4^{\circ}\text{C}$.

### Day 2 — `ture-run/combined_opt_day2.py`

* **Step 7 - Bind pA-Tn5:** the robot does one Dig-Wash wash, adds 50 µL pA-Tn5 mix, then mixes. At the pause, rotate for 30 min at room temperature, then resume.
* **Step 8 - Wash and tagment:** the robot does three Dig-300 washes, then adds 25 µL Tag buffer. After each wash, rotate for 5 min and return the plate to the magnet. At the final pause, incubate at $37^{\circ}\text{C}$ for 30 min in the thermomixer, and warm the GuHCl and SPRI beads.
* **Step 9 - Extract DNA:** the robot adds GuHCl and SPRI beads, does two ethanol washes, air-dries, elutes in 18 µL water, and moves 16 µL into the PCR plate. Collect the PCR plate at the end.

## How to Read the Code

* `add()` delivers a reagent and `mix()` mixes by pipetting.
* `capture()` engages the magnet and waits; `release()` disengages it.
* `remove_supernatant()` sends liquid to the waste.
* `protocol.pause()` waits until you press Resume; `protocol.delay()` waits for a set time.
* Each helper uses fresh tips, and reagent wells are mixed before every aspiration.

> **Check before using real reagents:** The scripts command `height_from_base` $= 1$ mm without demonstrating that it captures beads in this plate. They also leave nominal liquid behind during washes by aspirating 190 µL rather than the entire volume. In particular, Day 1's cell-buffer calculation does not include that carryover. Following the scripted volumes, Day 1 ends with nominally 80 µL per well (30 µL left after the final 190 µL removal, plus 50 µL antibody mix), but Day 2 starts by attempting to aspirate 190 µL. These volume assumptions need correction and physical validation before treating the scripts as a continuous experimental workflow.

## Problems Remaining

* Big runs require several tip refills
* There's no on-deck rotation or $37^{\circ}\text{C}$ step
* qPCR steps must be done by hand
* Bead loss to plastic if low-retention tips aren't available

## Future Work

* Optimise the aspiration height and retest steps 3 and 5
* Run end-to-end with real reagents and compare to a manual CUT&Tag
* Add Heater Shaker module for on-deck tagmentation
* Extend automation to steps 10-11 to allow set up on a 384 well plate for qPCR