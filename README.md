![ROAM / 06 two-piece touch guitar illustration](media/roam.svg)

# ROAM / 06

A six-string digital travel guitar that packs as two small pads. The left hand chooses frets. The right hand sweeps six independent touch lanes, captures a rhythm loop and plays a melody over it. Leave the fret module at home and the voice module can still strum three chords.

**Revision A · engineering prototype · no physical build yet.** The illustration shows proposed graphics. The case, touch response, power draw, cable fit and sound through headphones still need bench validation. Start with one sensor before ordering a full set of parts.

### Play before building

Download this repository and open [docs/index.html](docs/index.html) in a recent desktop Chromium browser. Choose **Em**, press **Space** and try changing the tone. The offline player runs the firmware's C++ playing and synthesis code compiled to WebAssembly. The browser adds latched frets, chord shortcuts and string mutes for mouse use. The hardware uses your fingers directly.

[Listen to a 10.5-second example](media/demo.wav) · A scripted Em–C–G–D pass, then a lead over the recorded loop. Generated on a computer with the actual synthesis and loop code and 12 dB of playback gain. No recorded guitar samples.

### How it plays

- **Standard tuning** from top to bottom is E2, A2, D3, G3, B3, E4. The physical surface has 36 capacitive fret pads and six strum lanes. There are no tensioned strings, bends or pressure sensing.
- **Three positions** cover frets 1–6, 6–11 and 11–16. Unfretted strings stay open. A held position is sampled at the instant a lane is struck.
- **Twelve voices** support six live strings and six loop strings. Three timbres use different harmonic weights and decay rates. Audio comes from the Teensy and PJRC audio shield, with mono sent to both headphone channels. USB MIDI transmits each string on its own channel.
- **Pocket mode** uses just the voice deck. Cycle among Em, C and G and sweep the same lanes. The C preset skips low E.
- **Power** comes from a USB supply or a pocket power bank. No computer, app or internal lithium pack is required to play.

| Design target | Revision A |
|---|---|
| One tray with faceplate | 162 × 102 × 31.6 mm before feet, screws and lamps |
| One module with slip cover | 167 × 107 × 40.6 mm before feet, strap and cable |
| Stacked pair | About 167 × 107 × 88 mm including 3 mm feet, excluding leads, straps and power bank |
| Audio | 44.1 kHz, 16-bit output, 128-sample audio blocks |
| Loop | Up to 12 seconds or 192 individual string strikes in volatile memory |
| Estimated parts | USD 151.10 for one pair, excluding headphones, supply, tools, labor, shipping, tax and order minimums |

### Build map

| Start here | Files |
|---|---|
| Play and troubleshoot | [Player guide](docs/play.md) · [Bench checklist](docs/verify.md) |
| Buy parts | [Bill of materials](hardware/bom.csv) · [Integration guide](docs/build.md) |
| Wire the instrument | [Wiring diagram](media/wiring.svg) · [Harness netlist](hardware/harness.csv) · [48 electrode links](hardware/electrodes.csv) |
| Order the two faceplates | [KiCad 9 sources](hardware/pcb) · [Fret Gerbers and drills](hardware/fab/fret.zip) · [Voice Gerbers and drills](hardware/fab/deck.zip) |
| Print and assemble | [STEP and STL models](hardware/case) · [Internal placement](media/placement.svg) |
| Build the electronics software | [PlatformIO project](firmware) · [Rebuild and test](docs/development.md) |

![Module wiring](media/wiring.svg)

### First build

Read the [assembly sequence](docs/build.md) before soldering. Build the voice deck first and run it alone. To compile and flash a **Teensy 4.0**, install PlatformIO Core and run the following commands from this repository.

```sh
cd firmware
pio run
pio run -t upload
```

Use only passive stereo headphones on the shield's 3.5 mm output. The sleeve carries a virtual ground. **Do not connect that jack to grounded audio equipment or a grounded scope.** Disconnect USB before changing module connections. Keep all pads untouched at startup.

### Verification and scope

Host tests cover the fret map, audio synthesis, decay, loop boundaries, timer wrap, control behavior, PCB exports, enclosure mesh closure and offline player audio. Static checks do not verify touch sensitivity, assembly tolerances or latency. [Test status and proposed bench gates](docs/verify.md) distinguish the two. No claim of patent novelty, manufacturing readiness or regulatory compliance is made.
