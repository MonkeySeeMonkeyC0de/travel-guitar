# Revision A · integration guide

**Build the voice deck first.** A single MPR121 breakout, the deck faceplate and the Teensy stack are enough to evaluate a working six-lane instrument before committing to the fret module. Use an ESD-safe bench and a temperature-controlled fine tip iron. Disconnect all power for assembly. Check every harness connection with a meter before connecting USB.

![Module placement](../media/placement.svg)

## 1. Prepare the custom parts

Order one of each [Gerber ZIP](../hardware/fab). Each archive contains a single design. Inspect both in a Gerber viewer. Expect two copper layers, two masks, two silk layers, one outline, one plated and one non-plated drill file. Use 156 × 96 × 1.6 mm FR-4, 1 oz outer copper, insulating solder mask on both sides, white markings, tented vias on both sides and lead-free finish. Black or dark blue mask fits the graphics. Avoid conductive or metallic coatings. There is no stencil. Do not add copper pours behind the electrodes.

The touch contacts are front copper under the mask. The 12 exposed rectangles per sensor are rear wire terminals. The LEDs have independent anode and cathode solder holes. All power, logic, LED resistors and sensor modules are wired behind the boards. These PCBs intentionally have no active circuitry or ground plane. The printable labels and Gerber front silkscreen are separate designs.

Inspect edge quality and verify 3.0 mm mounting holes centered at all combinations of X = 5, 78, 151 and Y = 5, 91 mm. Smooth sharp board edges without cutting into traces. Try a clear nonmetallic insulating film over the playing area, including all tented vias. Optional color overlays [fret](../hardware/pcb/fret-skin.svg) and [deck](../hardware/pcb/deck-skin.svg) print at actual size without page fitting. Use opaque nonconductive inks on dark adhesive PET, 0.15–0.25 mm total. Place their top-left corners at (7,12) mm. Fret art is 142 × 72 mm and deck art is 97 × 72 mm. Verify registration first on paper. The overlay replaces the clear film. Calibrate with the final film attached.

### Printed parts

Use the [case folder](../hardware/case). Print one fret-tray, one deck-tray, two travel-caps and one screw-test coupon. Units are mm. Print flat as supplied with the closed side on the bed, using PETG, 0.2 mm layers, four perimeters, five top and bottom layers and 20–30% infill as a starting point. No support should be needed. Use the STEP files for edits and the STL files for slicing. The two fit STEP assemblies include translucent caps and simplified component envelopes, not printable internals.

- Test the 2.5 × 8 mm thread-forming screws on the pilot coupon. Diameters run 1.95, 2.05, 2.15 mm from one end to the other. Identify by measuring. Choose a secure fit that does not split the boss. The tray uses 2.05 mm. Adjust the generator and reprint if the center hole fails. Hand drive, with about 6.4 mm of thread entering plastic through the PCB. An M2.5 machine screw is not interchangeable.
- Dry-fit the board. The nominal pocket is 156.9 × 96.9. The board rests at Z = 30 on six posts and the perimeter ledge. Verify both covers slip on before installing electronics. Nominal cap skirt clearance is 0.5 mm per side. Maximum component projection above PCB is 5.5 mm, leaving 1.5 mm under the cap.
- Use the board's top-left corner as XY origin with the lettering upright, X increasing right and Y down. CAD uses (X,−Y,Z) with Z from the outside bottom of the tray. The diagram above looks **through** the front. When working from the back, keep the low E edge at the top and reverse left and right. Match the printed identifiers.

## 2. Audio stack and controller

Use the [BOM](../hardware/bom.csv). Select **Teensy 4.0** and **PJRC Audio Adaptor revision D or D2**. Before soldering, dry-stack with the USB and headphone openings facing the same end. Verify the 3V3, GND, 0, 13 and 23 markings against the [PJRC photographs](https://www.pjrc.com/store/teensy3_audio.html). Match by signal. Do not rotate one board 180 degrees to make a connector fit.

Put the Teensy on top with its program button accessible and the shield below it. Both component sides face up. Align both 14-pin rows using straight 2.54 mm male headers. Keep at least 5 mm clear between PCB surfaces and check USB shell clearance. Use a temporary insulating spacer and tack two diagonal pins before soldering the rest. Trim projections to about 1 mm beyond solder. Verify isolation between adjacent posts and continuity through all 28 positions. Do not populate the SD socket, optional memory or volume potentiometer. Solder the control leads to the exposed ends of the matching stack pins, insulate, and add strain relief.

| Function | Connection |
|---|---|
| Power input | Teensy Micro-B, regulated USB 5 V from a data host or protected USB pack rated for at least 500 mA |
| Shield supplies | Only through the aligned full header stack. Keep VUSB/VIN in factory configuration. No second power feed. |
| Shield bus | T18 SDA, T19 SCL. Audio data/clock on T7, T8, T20, T21, T23 as routed by PJRC. |
| Touch bus | T17 SDA1, T16 SCL1. Wire1 at 100 kHz, separate from the codec. |
| Indicator outputs | T2, T3, T4, T5 through four independent 1 kΩ resistors. Return to logic GND. |
| Sound output | Shield TRS jack to passive stereo headphones, initially 32 Ω or higher. Leave line headers and MIC open. |

The headphone sleeve is **VGND**, a driven reference. Keep it insulated from USB, logic GND, the case, amps and test equipment. Do not use a grounded oscilloscope clip or connect to a mixer through the headphone output. The PJRC line outputs are outside this design.

## 3. Voice module

Read the [wiring diagram](../media/wiring.svg) and [harness netlist](../hardware/harness.csv) together. A CSV row is one electrical net. T refers to Teensy, M to the TCA, R to the voice touch controller and R1–R4 to resistors. Connect each group with insulated solder splices. Sleeve each resistor and joint separately. Leave short service loops. No 5 V on touch wiring or GPIO.

1. Fit D1 through D4 from the playing side at X = 106, 117, 128, 139 mm. Use 3 mm lamps with seated height ≤5.5 mm. The left hole per pair seen from the front is **+**, the anode. Confirm polarity with a meter. Wire each anode through its own resistor to the matching T2–T5 pin. Join all cathodes to logic GND. At 3.3 V even a shorted LED would draw at most 3.3 mA through 1 kΩ.
2. Use the STEMMA QT version of Adafruit #1982. Close the breakout's address solder bridge on **R only**, connecting ADDR to its local 3Vo. Confirm the label and schematic on the actual revision. Supply **VIN** from Teensy 3V3. Never feed the 3Vo output externally. Connect GND, SDA and SCL as in the netlist. Leave IRQ open.
3. Install R as described below. Test on the bench in solo mode before fitting J1 or attaching the left side.
4. Assemble the four-conductor harness. Put recessed contacts on the powered deck end, mark an arbitrary end cavity as 1 and mark the mating cavity by continuity. Number all four positions consistently through the mated pair. Use pin 1 = 3.3 V, 2 = GND, 3 = SDA1, 4 = SCL1. Do not rely on a precrimp supplier's colors. Use the matching keyed connectors only. Leave roughly 65 mm free lead per side outside the case. Keep the assembled upstream wire path under about 300 mm and check rise time.
5. Anchor the deck cable through the floor slots at X = 18 with a narrow nylon tie over insulated sleeving. Keep the locking head inside. Route the cable through the low-E edge notch at Z = 19–23. Keep the unmated powered connector insulated. This interface is custom and **not hot-pluggable**.

### All four touch cards

The MPR121s are mounted component side toward the tray bottom, with the backs facing the faceplate. Place each card on its own two 5 mm thick insulating foam strips. Use narrow strips on clear laminate areas away from jumper pads, connectors and joints. Verify the bond and electrical isolation. Align the long electrode edge parallel to Y and adjacent to the row of exposed lands. Seen through the front, the module lies to the **right** of its pad row.

| Card | PCB | Module left X | Rear land X | Action |
|---|---|---:|---:|---|
| F1 | Fret | 30 | 26 | Columns 1 and 2 |
| F2 | Fret | 78 | 74 | Columns 3 and 4 |
| F3 | Fret | 126 | 122 | Columns 5 and 6 |
| R | Deck | 78 | 74 | Lanes and controls |

The module top is Y ≈32.76. Align E11 with Y = 34.03 and E0 with Y = 61.97. The 13th hole at that edge is GND. **Exclude it from the twelve links.** On the rear of the custom PCB, solder the small rectangles numbered 11 down to 0 directly to the same numbered electrode holes on the breakout with insulated 30 AWG flexible links, typically 10–15 mm each. Pre-tin pads, use minimal heat, leave no bare bridges and support wires independently of the copper lands. Do not use long ribbon cable for the electrodes.

Each row takes two sequential channels. For row s starting at zero, E(11−2s) is the left fret or strum lane and E(10−2s) is the right fret or control. See the [complete map](../hardware/electrodes.csv). Skip both QT sockets and leave spare pads open. Route logic and power along edges, away from electrode wires.

## 4. Fret module

Mount M on 1–2 mm insulating foam on the floor in the rectangle X 41–72, Y 71–89. Attach the cable at X = 138 using the same technique as J1. Connect its J2 leads to M's upstream VIN, GND, SDA and SCL. Leave A0, A1, A2 and RESET at breakout defaults. Check for 0x70. Fan out 3.3 V and GND to the three sensor VIN and GND pins. Keep F1, F2, F3 address jumpers open at 0x5A. Connect each sensor to its own M output channel, SD0/SC0 → F1 SDA/SCL, SD1/SC1 → F2, SD2/SC2 → F3. Leave 3–7 open. Never tie downstream channels together.

The upstream voice sensor remains visible at 0x5B while the multiplexer selects a single 0x5A. Use the pull-ups already fitted to the listed breakouts. Check levels before adding anything. An unexpected solo-mode indication with the fret module present means the mux failed to acknowledge at startup.

## 5. Close and pack

The deck tray has a wide service opening for both connectors. Place the stack in the right-hand bay with both jacks facing outward, headphone and USB plugs accessible. Use a 3–4 mm closed-cell pad underneath, with cutouts around solder tails. Allow a stack envelope of X 116–155, Y 29–67 and Z 6–27. Check actual protrusions with both cables inserted. Pass a 2.5 mm tie through the two bay floor slots at X = 129 and around the stack with an insulating load spreader. If it would press on components or the card slot, use adhesive insulating supports on clear board edges instead. Anchor only after confirming port access, retention and clearance. Do not torque the USB connector against the case.

Complete the [bench checks](verify.md). Dress cables, check no shorts and no trapped leads, seat the faceplates and hand-tighten six screws per module in alternating order. Put four 3 mm rubber feet under each tray clear of the ties. Test again with covers removed. For travel, unplug all leads, fit each cap with its reliefs over the lead edge and retain with an elastic strap. The caps are slip covers. Store the two modules stacked, with unstrained pigtails alongside them. Keep the power bank external and follow its travel rules.
