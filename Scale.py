"""Scale raw test-stand TDMS data into engineering units.

Reads a raw RunData_*.tdms file written by hotdata.vi, applies the per-channel
linear scaling defined in channels.csv (value = raw * scale + offset) and writes
Scaled_<input name>.tdms to the current directory. Optionally plots every channel.

Usage:
    python Scale.py                      # prompts for the TDMS filename
    python Scale.py path/to/RunData.tdms

Channel table (channels.csv, next to this script):
    Pressure transducers (OPT, LFPT, M1, M2, IPT, EPT, PUPT): 0-10 V in,
    scale 10, offset 0, i.e. 0-100 bar.
    TODO: the 0-100 bar range and the bar unit are inferred from the data
    (e.g. OPT reads ~48 bar at rest, close to N2O vapour pressure at room
    temperature). Confirm against the sensor datasheets.

    Temperatures (T1, T2): 4-20 mA transmitters mapped linearly to -40..60 C,
    T = I * 6250 - 65 with I in amps (4 mA -> -40 C, 20 mA -> 60 C).

    SINK: passed through unscaled (raw volts).
"""

import csv
import os
import sys

from nptdms import TdmsFile, TdmsWriter, RootObject, GroupObject, ChannelObject

write_tdms = True     # Create Scaled_<name>.tdms
scale = True          # Apply scaling from channels.csv (False keeps raw volts / amps)
graph = True          # Show graphs

GROUP_NAME = "Sensors"
CHANNELS_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "channels.csv")


def load_channel_table(path=CHANNELS_CSV):
    """Return the channel table as a list of dicts with numeric scale/offset."""
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        row["scale"] = float(row["scale"])
        row["offset"] = float(row["offset"])
    return rows


def main():
    # Load file
    file_path = sys.argv[1] if len(sys.argv) > 1 else input("Enter TDMS filename: ")
    tdms_file = TdmsFile.read(file_path)
    print("Loaded:", file_path)

    # Print groups and channels
    for group in tdms_file.groups():
        print("Group:", group.name)
        for channel in group.channels():
            print("  Channel:", channel.name)

    group = tdms_file[GROUP_NAME]
    TIME = group["TIME"][:]

    # Scale block: build {output channel name: data}, in channels.csv order.
    # With scale = False the raw data is kept under the raw channel names.
    table = load_channel_table()
    data = {}
    for row in table:
        raw = group[row["channel"]][:]
        if scale:
            data[row["output_name"]] = raw * row["scale"] + row["offset"]
        else:
            data[row["channel"]] = raw

    # Write TDMS block
    if write_tdms:
        prefix = "Scaled_" if scale else "Raw_"
        new_name = prefix + os.path.basename(file_path)

        with TdmsWriter(new_name) as writer:
            objects = [
                RootObject(),
                GroupObject(GROUP_NAME),
                # Preserve timestamp column
                ChannelObject(GROUP_NAME, "Time", TIME),
            ]
            objects += [ChannelObject(GROUP_NAME, name, values)
                        for name, values in data.items()]
            writer.write_segment(objects)

        print(f"Created {new_name}")

    # Graph block: one subplot per channel on a shared (linked) time axis
    if graph:
        import math
        import matplotlib.pyplot as plt

        num_plots = len(data)
        cols = 2
        rows = math.ceil(num_plots / cols)

        # All plots zoom together
        fig, axes = plt.subplots(rows, cols, figsize=(14, 3 * rows), sharex=True)
        axes = axes.flatten()

        for i, (name, values) in enumerate(data.items()):
            axes[i].plot(TIME, values)
            axes[i].set_title(name)
            axes[i].set_ylabel(name)
            axes[i].grid()

        # Hide unused plots
        for j in range(num_plots, len(axes)):
            axes[j].axis("off")

        fig.supxlabel("Time")
        fig.suptitle("Sensor Dashboard (Linked Time)", fontsize=16)

        plt.tight_layout()
        plt.show()


if __name__ == "__main__":
    main()
