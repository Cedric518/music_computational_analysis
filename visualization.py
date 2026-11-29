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

#LOOPS------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def plot_loops_separate(R, loops, bar_lengths):
    #xaxis
    time_axis = _time_axis(loops, bar_lengths)
    #axes
    fig, axes = plt.subplots(len(loops.columns), sharex=True, figsize=(14, 2 * len(loops.columns)), layout='constrained')
    #styles
    for ax in axes:
        _set_style(ax)

    #plot values
    for i, (col_name, col) in enumerate(loops.items()):
        axes[i].set_ylabel(str(col_name))
        if col_name == 'total_loops':
            axes[i].plot(time_axis, col.values, label=str(col_name), drawstyle='steps-post', color='black', zorder=3)
        else:
            axes[i].plot(time_axis, col.values, label=str(col_name), drawstyle='steps-post', alpha=0.8)

    return fig
def plot_loops_together(R, loops, bar_lengths):
    #xaxis
    time_axis = _time_axis(loops, bar_lengths)
    #axes
    fig, ax = plt.subplots(figsize=(14,9), layout='constrained')
    #style
    _set_style(ax)

    #plot values
    for col_name, col in loops.items():
        if col_name == 'total_loops':
            ax.plot(time_axis, col.values, label=str(col_name), drawstyle='steps-post', color='black', zorder=3)
        else:
            ax.plot(time_axis, col.values, label=str(col_name), drawstyle='steps-post', alpha=0.8)
    ax.legend(loc='upper left', bbox_to_anchor=(1.01, 1), frameon=False)

    return fig
#MOVEMENTS------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def plot_movement_separate(R, loops, bar_lengths):
    #xaxis
    time_axis = _time_axis(R, bar_lengths)
    #axes
    fig, axes = plt.subplots(len(R.columns), sharex=True, figsize=(14, 2 * len(R.columns)), layout='constrained')
    #styles
    for ax in axes:
        _set_style(ax)

    #plot values
    for i, (col_name, col) in enumerate(R.items()):
        axes[i].set_ylabel(str(col_name))
        if col_name == 'total_movement':
            axes[i].plot(time_axis, col.values, label=str(col_name), drawstyle='steps-post', color='black', zorder=3)
        else:
            axes[i].plot(time_axis, col.values, label=str(col_name), drawstyle='steps-post', alpha=0.8)
    return fig

def plot_movement_together(R, loops, bar_lengths):
    #xaxis
    time_axis = _time_axis(R, bar_lengths)
    #axis
    fig, ax = plt.subplots(figsize=(14,9), layout='constrained')
    #style
    _set_style(ax)

    #plot values
    for col_name, col in R.items():
        if col_name == 'total_movement':
            ax.plot(time_axis, col.values, label=str(col_name), drawstyle='steps-post', color='black', zorder=3)
        else:
            ax.plot(time_axis, col.values, label=str(col_name), drawstyle='steps-post', alpha=0.8)
    ax.legend(loc='upper left', bbox_to_anchor=(1.01, 1), frameon=False)

    return fig

#TOGETHER------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def plot_compare_separate(R, loops, bar_lengths):
    GRAY, BLUE = '#9a9893', '#2a78d6'
    #xaxis
    time_axis = _time_axis(R, bar_lengths)
    #axes
    if len(loops.columns) != len(R.columns):
        raise ValueError('len(loops.columns) != len(R.columns)')
    fig, axes = plt.subplots(len(loops.columns), sharex=True, figsize=(14, 2 * len(loops.columns)), layout='constrained')
    #styles
    for ax in axes:
        _set_style(ax)
        ax.yaxis.set_major_locator(MultipleLocator(12))

    for i, (col_name, col) in enumerate(R.items()):
        axes[i].set_ylabel(str(col_name))
        loop_col = loops.iloc[:, i]
        axes[i].plot(time_axis, col.values, label=str(col_name), drawstyle='steps-post', color=GRAY, linewidth=1.2)
        axes[i].plot(time_axis, loop_col.values * 12, label=str(col_name), drawstyle='steps-post', color=BLUE, linewidth=2, zorder=3)
    axes[0].legend(['movement (R)', 'loops × 12'], loc='upper left', frameon=False)

    return fig

PLOT = {
    ('loops', 'separate'): plot_loops_separate,
    ('loops', 'together'): plot_loops_together,
    ('movement', 'separate'): plot_movement_separate,
    ('movement', 'together'): plot_movement_together,
    ('compare', 'separate'): plot_compare_separate,
}