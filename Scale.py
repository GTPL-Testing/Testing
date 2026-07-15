from nptdms import TdmsFile, TdmsWriter, RootObject, GroupObject, ChannelObject

write_tdms = True     # Create Scaled.tdms
scale = True          # Apply scaling
graph = True          # Show graphs

# Load file  
file_path = input("Enter TDMS filename: ")
tdms_file = TdmsFile.read(file_path)
print("Loaded:", file_path)

# Print groups and channels
for group in tdms_file.groups():
    print("Group:", group.name)
    for channel in group.channels():
        print("  Channel:", channel.name)

# Scaling functions 
def scale_10(group, channel_name):
    channel = group[channel_name]
    voltage = channel[:]
    return voltage * 10

def scale_temp(group, channel_name):
    channel = group[channel_name]
    voltage = channel[:]
    return voltage * 6250 - 65

# Scale block
if scale:
    group = tdms_file["Sensors"]
    TIME = group["TIME"][:]

    OPT  = scale_10(group, "OPT")
    LFPT = scale_10(group, "LFPT")
    M1   = scale_10(group, "M1")
    M2   = scale_10(group, "M2")
    IPT  = scale_10(group, "IPT")
    EPT  = scale_10(group, "EPT")
    PUPT = scale_10(group, "PUPT")
    SINK = group["SINK"][:]
    T1   = scale_temp(group, "T1")
    T2 = scale_temp(group, "T2")

# Write TDMS block 
if write_tdms:
    import os
    base = os.path.basename(file_path)
    new_name = "Scaled_" + base

    with TdmsWriter(new_name) as writer:
        root = RootObject()
        group_name = "Sensors"
        group_obj = GroupObject(group_name)

        writer.write_segment([
            root,
            group_obj,

            # Preserve timestamp column
            ChannelObject(group_name, "Time", TIME),
            # Scaled channels
            ChannelObject(group_name, "OPT_scaled", OPT),
            ChannelObject(group_name, "LFPT_scaled", LFPT),
            ChannelObject(group_name, "M1_scaled", M1),
            ChannelObject(group_name, "M2_scaled", M2),
            ChannelObject(group_name, "IPT_scaled", IPT),
            ChannelObject(group_name, "EPT_scaled", EPT),
            ChannelObject(group_name, "PUPT_scaled", PUPT),
            ChannelObject(group_name, "Sink_scaled", SINK),
            ChannelObject(group_name, "T1_scaled", T1),
            ChannelObject(group_name, "T2_scaled", T2)
        ])

    print(f"Created {new_name}")

# Graph block 
# Shared time axis
if graph:
    import matplotlib.pyplot as plt
    import math

    scaled_data = {
        "OPT_scaled": OPT,
        "LFPT_scaled": LFPT,
        "M1_scaled": M1,
        "M2_scaled": M2,
        "IPT_scaled": IPT,
        "EPT_scaled": EPT,
        "PUPT_scaled": PUPT,
        "SINK": SINK,
        "T1_scaled": T1,
        "T2_scaled": T2
    }

    num_plots = len(scaled_data)
    cols = 2
    rows = math.ceil(num_plots / cols)

    # All plots zoom together
    fig, axes = plt.subplots(rows, cols, figsize=(14, 3 * rows), sharex=True)
    axes = axes.flatten()

    for i, (name, data) in enumerate(scaled_data.items()):
        axes[i].plot(TIME, data)
        axes[i].set_title(name)
        axes[i].set_ylabel(name)
        axes[i].grid()

    # Hide unused plots
    for j in range(i + 1, len(axes)):
        axes[j].axis('off')

    fig.supxlabel("Time")
    fig.suptitle("Sensor Dashboard (Linked Time)", fontsize=16)

    plt.tight_layout()
    plt.show()

"""# Unshared time axis (Independent zoom)
if graph:
    import matplotlib.pyplot as plt
    import math

    scaled_data = {
        "OPT_scaled": OPT,
        "LFPT_scaled": LFPT,
        "M1_scaled": M1,
        "M2_scaled": M2,
        "IPT_scaled": IPT,
        "EPT_scaled": EPT,
        "PUPT_scaled": PUPT,
        "SINK": SINK,
        "T1_scaled": T1,
        "T2_scaled": T2
    }

    num_plots = len(scaled_data)
    cols = 2
    rows = math.ceil(num_plots / cols)

    # 🔑 KEY DIFFERENCE: sharex=False
    fig, axes = plt.subplots(rows, cols, figsize=(14, 3 * rows), sharex=False)
    axes = axes.flatten()

    for i, (name, data) in enumerate(scaled_data.items()):
        axes[i].plot(TIME, data)
        axes[i].set_title(name)
        axes[i].set_xlabel("Time")
        axes[i].set_ylabel(name)
        axes[i].grid()

    # Hide unused plots
    for j in range(i + 1, len(axes)):
        axes[j].axis('off')

    fig.suptitle("Sensor Dashboard (Independent Zoom)", fontsize=16)
    plt.tight_layout()
    plt.show()"""
    

        



        





