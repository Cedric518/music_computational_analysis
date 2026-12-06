import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, MaxNLocator


def _time_axis(data, bar_lengths):
    # measure + how far into the bar: 0 = on the barline, 0.5 = halfway through
    return [float(measure + offset / bar_lengths.get(measure, 1)) for measure, offset in data.index]

def _set_style(ax):
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(True, linestyle='--', alpha=0.5, zorder=1)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))

#SEPARATE------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def plot_separate(data, bar_lengths):
    #xaxis
    time_axis = _time_axis(data, bar_lengths)
    #axes
    fig, axes = plt.subplots(len(data.columns), sharex=True, figsize=(14, 2*len(data.columns)), layout='constrained')
    #styles
    for ax in axes:
        _set_style(ax)


    #plot values
    for i, (col_name, col) in enumerate(data.items()):
        axes[i].set_ylabel(str(col_name))
        if 'total' in col_name:
            axes[i].plot(time_axis, col.values, label=str(col_name), drawstyle='steps-post', color='black', zorder=3)
        else:
            axes[i].plot(time_axis, col.values, label=str(col_name), drawstyle='steps-post', alpha=0.8)
    return fig

#TOGETHER------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def plot_together(data, bar_lengths):
    #xaxis
    time_axis = _time_axis(data, bar_lengths)
    #ax
    fig, ax = plt.subplots(figsize=(14,9), layout='constrained')
    #style
    _set_style(ax)

    #plot values
    for col_name, col in data.items():
        if 'total' in col_name:
            ax.plot(time_axis, col.values, label=str(col_name), drawstyle='steps-post', color='black', zorder=3)
        else:
            ax.plot(time_axis, col.values, label=str(col_name), drawstyle='steps-post', alpha=0.8)
    ax.legend(loc='upper left', bbox_to_anchor=(1.01, 1), frameon=False)
    return fig

#COMPARE------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def plot_compare(data_set, bar_lengths, d=12):        
    data1, *_ = data_set.values()
    #xaxis
    time_axis = _time_axis(data1, bar_lengths)
    #axes
    fig, axes = plt.subplots(len(data1.columns), sharex=True, figsize=(14, 2*len(data1.columns)), layout='constrained')
    #style
    for ax in axes:
        _set_style(ax)
        ax.yaxis.set_major_locator(MultipleLocator(d))
    UNIT = {
        'movement': 1,
        'distance': 1,
        'loops': d
    }

    COLOR = {
        'movement': '#9a9893',
        'distance': '#f47230',
        'loops': '#2a78d6'
    }

    LABEL = {
        'movement': 'movement',
        'distance': 'distance',
        'loops': f'loops × {d}'
    }

    for i, col_name in enumerate(data1.keys()):
        axes[i].set_ylabel(str(col_name))

    for data_type, data in data_set.items():
        for i, (col_name, col) in enumerate(data.items()):
            if axes[i].get_ylabel() == col_name:
                axes[i].plot(time_axis, col.values * UNIT[data_type], label=LABEL[data_type], drawstyle='steps-post', color=COLOR[data_type], linewidth=1.2)
            elif 'total' in col_name:
                axes[i].plot(time_axis, col.values * UNIT[data_type], label=LABEL[data_type], drawstyle='steps-post', color=COLOR[data_type], linewidth=1.2)
    axes[0].legend(loc='upper left', bbox_to_anchor=(1.01, 1), frameon=False)
    return fig

STYLE = {
    'together': plot_together,
    'separate': plot_separate,
}