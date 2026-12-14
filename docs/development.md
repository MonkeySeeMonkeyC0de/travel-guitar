# Building from source

Run commands from the repository root unless noted. Source and generated files are both provided so building electronics does not require installing CAD tools.

## Embedded build

Install PlatformIO Core (tested with 6.2.0) and make the `pio` command available. From the repository root run the following.

```sh
pio run -d firmware -e teensy40
pio run -d firmware -e teensy40 -t upload
```

The first build needs internet access. Teensy platform 5.0.0 pulls Teensyduino framework 1.159.0, the ARM compiler and PJRC libraries. Choose a data-capable USB cable and keep the Teensy program button accessible. If automatic reset fails, press the board's program button when prompted by the uploader. The build output for a separate Teensy Loader is `firmware/.pio/build/teensy40/firmware.hex`. Never flash that image to a different target. Build locally to obtain the binary and bundled dependency notices.

- [main.cpp](../firmware/src/main.cpp) initializes SGTL5000, LEDs and MPR121s, reads touch status, sends USB MIDI, services serial diagnostics and feeds I²S. A missing mux at boot selects solo mode. A failed sensor read during operation silences playback and latches a fault until reset.
- [engine.h](../firmware/include/engine.h) translates bitmasks into pitches and schedules MIDI and sound events. It uses unsigned time differences so a normal millis rollover does not interrupt a take. A read frame is not a perfectly simultaneous snapshot. F1, F2, F3 then R are sampled in sequence.
- [synth.h](../firmware/include/synth.h) generates six harmonics per voice using a 32-bit phase accumulator, 1,024-point sine table, exponential mode damping, attack smoothing, short retrigger tails and a bounded mix. The design uses equal temperament with A4 = 440 Hz. It is a stylized pluck. It does not simulate string tension or sense finger force.

## Verification and exports

```sh
sh tools/test.sh
sh tools/listen.sh
```

The first command requires a C++17 compiler, Python 3 and Node.js 18 or newer. It runs host tests and checks committed fabrication archives, STL files and the web runtime. The second requires FFmpeg and a little-endian host. It regenerates the demo from scripted pad touches. The browser and embedded builds share the two core headers.

To rebuild the offline HTML, install Zig 0.13.0 and Python 3, then run `sh tools/web.sh`. It compiles [core.cpp](../tools/web/core.cpp) to WebAssembly and embeds it in [the page template](../tools/web/page.html). The small local math header forwards sin and pow to browser Math. The page runs without external resources. The browser schedules touch and loop frames on its main thread and uses ScriptProcessorNode for compatibility with local files. Use a recent desktop Chromium build with WebAssembly and Web Audio enabled. Browser playback timing is an approximation.

## Hardware sources

- [layout.py](../tools/layout.py) owns the faceplate coordinates. The electrode and harness CSV files are the assembly netlists. The KiCad files describe passive faces and LED landing points only. The purchased PCBs retain their manufacturers' circuitry.
- Regeneration replaces generated assets. Commit any manual edits first. With KiCad 9.0.2 installed, run `python3 tools/boards.py` using the interpreter exposing `pcbnew`, then `sh tools/fab.sh`. On Debian the interpreter may be `/usr/bin/python3`. Keep the versioned .kicad_pro files for clearance settings. KiCad UUIDs and timestamps can change between generations. The script exits on DRC violations. Inspect archive contents and drills before ordering.
- With Python 3.12 and CadQuery 2.7.0, run `python3 tools/case.py` to regenerate STEP and STL exports and check pairwise intersections. To change screw pilots, edit the boss radius 1.025 in the tray function after testing the coupon.
- Run `python3 tools/diagram.py` to regenerate the diagrams, product illustration and skin artwork using Python's standard library. If you change panel dimensions or connector order, review constants in the firmware, artwork, tests, case and build guide together. Run `sh tools/test.sh` again.

## Component references

- [Teensy 4.0 pinout and power](https://www.pjrc.com/store/teensy40.html) and [PJRC audio board pin mapping and schematics](https://www.pjrc.com/store/teensy3_audio.html)
- [Adafruit 1982](https://www.adafruit.com/product/1982), [breakout PCB sources](https://github.com/adafruit/Adafruit-MPR121-PCB) and [datasheet downloads](https://learn.adafruit.com/adafruit-mpr121-12-key-capacitive-touch-sensor-breakout-tutorial/downloads)
- [Adafruit 2717](https://www.adafruit.com/product/2717) and [multiplexer PCB sources](https://github.com/adafruit/Adafruit-TCA9548A-I2C-Multiplexer-PCB)

The board drawings and illustrations here are specific to this design. External parts, libraries, toolchains and trademarks remain subject to their respective terms. A public reuse license has not been selected.
