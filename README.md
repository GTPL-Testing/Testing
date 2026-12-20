# GTPL Test Stand Data

Test-stand data from GT Propulsive Landers, Spring 2026. The engine is an
N2O / paraffin hybrid, 1000 N thrust class, with a design chamber pressure of
40 bar.

Raw data is stored with Git LFS (`*.tdms`, `*.tdms_index`). To clone without
downloading every file, use `GIT_LFS_SKIP_SMUDGE=1 git clone ...` and then
`git lfs pull --include "<folder>/<file>"` for the runs you need.

## Contents

| Path | What it is |
| --- | --- |
| `hotdata.vi` | LabVIEW VI used to acquire the April runs (writes `RunData_*.tdms`). |
| `Scale.py` | Converts a raw `RunData_*.tdms` file into engineering units and plots it. |
| `channels.csv` | Per-channel scaling table read by `Scale.py`. |
| `02212026/` | 2026-02-21 cold flows. |
| `04042026/` | 2026-04-04 single short run. |
| `04102026/` | 2026-04-10 test day, including the hotfire runs. |
| `04172026/` | 2026-04-17 test day. |
| `stand-logs/` | CSVs written by the Python stand controller (`lander/ground/stand/legacy-python`) during the spring 2026 tests: time in seconds and the commanded valve positions (and load-cell readings where logged), one file per run. Names give the date (M-D, 2026) and the valve settings. Moved here from the controller's `data_logs/` folder so all test data lives in this repo. |

## Test days

What was run is inferred from folder names, file names and the data itself.
There are no written test notes in this repo, so treat the descriptions below
as a starting point and correct them if you were there.

Durations are approximate (raw data is logged at 1 kHz). Times in the file
names are local time (EDT); the `TIME` channel inside each file is UTC.

### 2026-02-21: cold flows (`02212026/`)

`02212026_coldflow.zip` holds five LabVIEW Measurement files
(`coldflow.lvm`, `coldflow_1.lvm` to `coldflow_4.lvm`), logged at 500 Hz with
columns `M2, M1, IPT, EPT, OPT, LFPT, T1, T2`. Unlike the April data these
values are already scaled by LabVIEW (pressures in bar even though the header
says Volts, temperatures in C). OPT peaks at roughly 41 to 49 bar in each file.

### 2026-04-04: short run (`04042026/`)

`RunData_2026-04-04_11-48-06.tdms`, about 11 s. All pressure channels read
about 0, so this looks like a DAQ checkout rather than a flow test.

### 2026-04-10: hotfire day (`04102026/`)

19 raw runs from 12:00 to 19:35. `04102026_Hotfire.zip` contains copies of the
four runs treated as the hotfire attempts:

| Run | Approx. duration | Notes |
| --- | --- | --- |
| `RunData_2026-04-10_18-55-23` | 298 s | In hotfire zip. No chamber pressure rise (EPT peak ~0.2 bar). |
| `RunData_2026-04-10_19-00-23` | 393 s | In hotfire zip. EPT peak ~7.0 bar, M1 peak ~57.9 bar. |
| `RunData_2026-04-10_19-29-53` | 308 s | In hotfire zip. No chamber pressure rise (EPT peak ~0.3 bar). |
| `RunData_2026-04-10_19-35-05` | 188 s | In hotfire zip. EPT peak ~17.8 bar, M1 peak ~47.8 bar. |

The earlier runs that day (12:00 to 18:32) range from a few seconds to about
28 minutes. Their purpose is not recorded. Runs
`17-01-52` and `17-16-39` were also scaled by the team at the time.

### 2026-04-17: test day (`04172026/`)

17 raw runs from 15:55 to 20:19. Four files (`19-22-37`, `19-22-41`,
`19-45-25`, `19-45-31`) are 155 bytes and contain no data. Runs the team
scaled at the time: `19-08-23`, `19-17-06`, `19-35-35`, `19-45-57`,
`19-54-14`, `20-19-37`. These have not been checked in detail for this README.

## Running Scale.py

Requirements: Python 3, `npTDMS`, `numpy`, `matplotlib`
(`pip install npTDMS numpy matplotlib`).

```
python Scale.py 04102026/RunData_2026-04-10_19-35-05.tdms
```

If no file is given it prompts for one. It writes
`Scaled_<input name>.tdms` to the current directory and opens a dashboard with
one subplot per channel on a shared time axis. Flags at the top of the script:

- `write_tdms`: write the output file.
- `scale`: apply `channels.csv`. With `scale = False` the raw volts / amps are
  written to `Raw_<input name>.tdms` and plotted instead.
- `graph`: show the plots.

`Scaled_*` and `Raw_*` outputs are derived files and are not committed
(both are in `.gitignore`); regenerate them from the raw files.

### Channel table (`channels.csv`)

Each channel is scaled linearly: `value = raw * scale + offset`.

| Channel | DAQ input | Raw signal | Output | scale | offset |
| --- | --- | --- | --- | --- | --- |
| OPT, LFPT, M1, M2, IPT, EPT, PUPT | cDAQ1Mod1/ai0 to ai6 | 0-10 V | 0-100 bar | 10 | 0 |
| SINK | cDAQ1Mod1/ai7 | V | V (unscaled) | 1 | 0 |
| T1, T2 | cDAQ1Mod2/ai0, ai1 | 4-20 mA | -40 to 60 C | 6250 | -65 |

- Pressure transducers: the 0-100 bar range and the bar unit are inferred, not
  documented. Evidence: OPT reads about 48 bar at rest, close to N2O vapour
  pressure at room temperature, and the February LabVIEW-scaled cold-flow
  files show the same magnitudes. **TODO: confirm the range and unit of each
  transducer against its datasheet** and update `channels.csv`.
- Temperatures: 4-20 mA transmitters mapped linearly to -40..60 C, so
  `T = I * 6250 - 65` with I in amps (4 mA gives -40 C, 20 mA gives 60 C).
- Channel name expansions (other than IPT, the injector PT) are not
  documented. EPT is very likely chamber pressure, and OPT the oxidizer tank.

## Known issues

- **IPT (injector PT) reads ~0 in every run checked.** In the five February
  cold-flow files it stays within about +-1.5 bar while M2 peaks at 28 to
  47 bar. In the four April 10 hotfire runs it stays at about 0
  (within +-4.4 bar of noise). The sensor or its wiring was likely not working;
  do not use IPT for injector pressure drop.
- **Hotfire chamber pressure was far below design.** The best April 10
  hotfire (`RunData_2026-04-10_19-35-05`) peaks at about 17.8 bar on EPT,
  versus the 40 bar design chamber pressure.
- Pressure units and ranges are unconfirmed (see the TODO above).
- Timestamps written by `Scale.py` can differ from the raw `TIME` channel by
  up to 1 microsecond (TDMS timestamp round trip in npTDMS). This was already
  the case with the original script.
