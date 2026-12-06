#modules
from pathlib import Path
from piece import Piece
from visualization import STYLE, plot_compare
#libraries
from music21 import pitch, exceptions21
import argparse
import matplotlib.pyplot as plt

#returns a dictionary '(instrument, part)': Pitch object of the tonic
def ask_starting_points(suggestions, labels):
    starting_points = {}
    print('input midi number or pitch name with octave for starting point: \n part | enter for default (suggested by software)')
    for (instrument_number, part), suggestion in suggestions.items():
        while True:
            #accept user input, default to suggestion (press enter)
            answer = input(f'{labels[(instrument_number, part)]} | [{pitch.Pitch(suggestion)}|{suggestion}]: ').strip() or str(suggestion)

            try:
                #handles the problem that user inputs are always string
                #isdigit() accepts positive integers
                if answer.isdigit():
                    if 12 <= int(answer) <= 127:
                        suggest_pitch_object = pitch.Pitch(int(answer))
                    else:
                        raise ValueError('midi number needs to be between 12 and 127')
                else:
                    suggest_pitch_object = pitch.Pitch(answer) #raise PitchException if not a pitch
                    if suggest_pitch_object.octave == None:
                        raise ValueError('input should be either nameWithOctave or midi number, i.e. D#4 or 63')
                    
                starting_points[(instrument_number, part)] =suggest_pitch_object

            except exceptions21.Music21Exception as e:
                print(' ', e)
                print('input should be either nameWithOctave or midi number, i.e. D#4 or 63')
                continue

            except ValueError as e:
                print(' ', e)
                continue

            break
    return starting_points

def _unique_path(path):
    n = 1
    new_path = path
    while new_path.exists():
        new_path = path.with_stem(f'{path.stem}_{n}')
        n += 1
    return new_path

def main():
    #command lines
    parser = argparse.ArgumentParser(description='Analyse a score and plot its loops')
    parser.add_argument('score', help='file name inside music_sheets/')
    parser.add_argument('data', nargs='*', choices=['loops', 'movement', 'distance'], help = 'types of data to analyze, options are loops, movement, and distance. pass in more than one for comparison. e.g. loops distance')
    parser.add_argument('--modulo', type=int, default=12, help='determine how many semitones create a loop')
    parser.add_argument('--style', choices=['separate', 'together'], help='separate or together', default='separate')
    parser.add_argument('-s', '--save', action='store_true', help='save the plot as a PNG instead of showing it')
    parser.add_argument('-m', '--measures', nargs=2, type=int, metavar=('START', 'END'), help='only show these measures, e.g. --measures 30 40')
    parser.add_argument('-d', '--default', action='store_true', help='use the suggested starting points without asking')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('-i', '--include', nargs='+', metavar='VOICE', help='only include these voices, e.g. --include Piano_1 Violin_1')
    group.add_argument('-x', '--exclude', nargs='+', metavar='VOICE', help='exclude these voices, e.g. --exclude Piano_1 Violin_1')
    parser.add_argument('--list-voices', action='store_true', help='see what are the voices contained in this file')
    args = parser.parse_args()

    #initial error checks
    if not args.list_voices and not args.data:
        parser.error('missing types of data to analyze, options are loops, movement, and distance. pass in more than one for comparison. e.g. loops distance')
    if args.modulo < 1:
        parser.error('modulo has to be larger than 1')
    if len(args.data) != 1 and args.style == 'together':
        parser.error('multiple data does not support together')

    #get file path of the music xml
    ROOT = Path(__file__).resolve().parent
    file_path = ROOT / 'music_sheets' / args.score
    piece = Piece(file_path)

    #change columns name from ('P1', '1') to Piano_1 format for user
    labels = piece.get_voice_labels()

    #for --list-voices
    if args.list_voices:
        suggestions = {key: s for key, s in piece.get_starting_point_suggestion(args.modulo).items()}
        for (instrument_number, part), suggestion in suggestions.items():
            pitch_object = pitch.Pitch(suggestion)
            print(f"{labels[(instrument_number, part)]}: {pitch_object.nameWithOctave, pitch_object.midi}")
        return

    # only leave the voices requested
    unknown = []
    if args.include:
        chosen = [key for key, name in labels.items() if name in args.include]
        unknown = [name for name in args.include if name not in labels.values()]
    elif args.exclude:
        chosen = [key for key, name in labels.items() if name not in args.exclude]
        unknown = [name for name in args.exclude if name not in labels.values()]
    else:
        chosen = list(labels)

    #error checks
    if unknown:
        parser.error(f"unknown voices: {', '.join(unknown)}. Choose from: {', '.join(list(labels.values()))}")
    if not chosen:
        parser.error(f"every voice was excluded, nothing left to plot. Choose from {', '.join(list(labels.values()))}")

    # get starting points from user input
    suggestions = {key: s for key, s in piece.get_starting_point_suggestion(args.modulo).items() if key in chosen}
    if args.default:
        starting_points = {key: pitch.Pitch(suggestion) for key, suggestion in suggestions.items()}
    else:
        starting_points = ask_starting_points(suggestions, labels)

    #get data
    R = piece.get_R(starting_points)
    loops = piece.get_loops(R, args.modulo)
    distance = piece.get_distance(R)


    # only leave the measures requested
    if args.measures is not None:
        start, end = args.measures
        if start > end:
            parser.error('ending measure must be larger than starting measure, e.g. 30, 40')
        keep = [start <= measure <= end for measure, offset in R.index]
        R = R[keep]
        loops = loops[keep]
        distance = distance[keep]

    data = {
        'movement': R.rename(columns=labels),
        'loops': loops.rename(columns=labels),
        'distance': distance.rename(columns=labels)
    }

    #if more than one data type is passed then compare them, else display the data in the requested style (separate, together)
    if len(args.data) == 1:
        fig = STYLE[args.style](data[args.data[0]], piece.bar_lengths)
    else:
        dataset ={name: data[name] for name in args.data}
        fig = plot_compare(dataset, piece.bar_lengths, args.modulo)

    if args.save:
        plots_dir = ROOT / 'plots'
        plots_dir.mkdir(exist_ok=True)
        if args.measures is not None:
            save_to = plots_dir / f'{Path(args.score).stem}_{args.data}_{args.style}_{start}_to_{end}.png'
        else:  
            save_to = plots_dir / f'{Path(args.score).stem}_{args.data}_{args.style}.png'
        save_to = _unique_path(save_to)
        fig.savefig(save_to)
        print(f'figure has been saved to {save_to}')
    else:
        plt.show()


if __name__ == '__main__':
    main()