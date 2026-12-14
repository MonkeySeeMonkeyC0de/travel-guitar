# Playing ROAM / 06

## Two modules

Set the pads on a table with the labels upright, fret pad left and voice pad right. They can sit at different angles. Connect their keyed leads **before** plugging USB into the voice module. Keep hands and conductive objects away from the pads for two seconds. One steady green LED identifies the active position. Put on passive headphones after startup. Start with the volume low.

The nearest edge to your body is the high E side. The top row is the bass string. Use the first green light for open chords. Each column adds one semitone, moving left to right. Touch a fret first, then tap its matching lane on the right. Multiple fingers on the same string select the highest occupied fret. A free row rings open. The pitch holds until you strike that lane again or its four-second voice limit expires. Releasing the fret leaves the note ringing.

| Shape | E2 | A2 | D3 | G3 | B3 | E4 |
|---|---:|---:|---:|---:|---:|---:|
| Em | 0 | 2 | 2 | 0 | 0 | 0 |
| C | skip | 3 | 2 | 0 | 1 | 0 |
| G | 3 | 2 | 0 | 0 | 0 | 3 |
| D | skip | skip | 0 | 2 | 3 | 2 |

For Em, place two fingertips on the second column of the A and D rows and sweep top to bottom. For D, begin the sweep on the third lane. In two-module mode a skipped row means you physically avoid that lane. A finger held on a lane triggers once. Lift before the next attack. The chords above all use the first position.

## Voice controls

| Pad | Tap |
|---|---|
| BANK | Cycle 1–6 → 6–11 → 11–16. The three numbers above each fret are the three possible pitches in frets above open. |
| TONE | Glass → Wire → Felt. Changes subsequent notes only. |
| LOOP | Start recording → close and repeat → stop and erase. Red flashes during recording and stays on during repeat. |
| KILL | Silence both layers and erase the loop. Release all deck contacts before playing again. |
| VOL − / VOL + | Move one step from 0 through 6. Starts at 2. Level 0 silences headphone synthesis while MIDI can still transmit. |

Record a rhythm and tap LOOP on the following downbeat. The first tap marks time zero, including any silence. A take shorter than 300 ms or without strikes is discarded. At 12 seconds or 192 events, playback starts automatically. Six strings in one sweep consume six events. Events remember note, string and timbre, so BANK and TONE remain free for a lead. There is no quantization, layering of additional takes or persistent storage. Removing power loses the take.

## Voice module alone

Unplug USB, disconnect the fret lead and reconnect USB. A green lamp that briefly goes dark every 1.2 seconds signals stand-alone mode. BANK now selects Em, C or G. C automatically omits the bass string. A broken fret connection can also cause this mode. If unexpected, disconnect power and recheck the harness.

## Computer use

The USB data cable exposes serial diagnostics and MIDI. Live MIDI uses channels 1 through 6 in string order and loop notes use 7 through 12. Velocity is fixed at 92. TONE selects the internal sound only. MIDI note-offs occur on restrike, timeout, loop clear for loop voices, or KILL. No USB audio streaming is provided.

The local [web player](index.html) latches one fret per row. Click it again to release. The name beside a row toggles a mute. Browser shortcuts reset the bank to position 1 when loading chords. A/S/D/F/G/H play individual lanes, Space sweeps, Escape clears. Hiding the tab stops playback. Browser timing and volume differ from the embedded audio path.
