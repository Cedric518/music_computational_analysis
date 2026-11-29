#modules
from pathlib import Path
from piece import Piece
from visualization import PLOT
#libraries
from music21 import pitch, exceptions21
import argparse
import matplotlib.pyplot as plt

#returns a dictionary '(instrument, part)': Pitch object of the tonic
def ask_starting_points(suggestions, labels):
    starting_points = {}
    print('input midi number or pitch name with octave for starting point: \n part | enter for default (suggested by software)')
    for (instrument_number, part), suggestion in suggestions:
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

def main():
    #command lines
    parser = argparse.ArgumentParser(description='Analyse a score and plot its loops')
    parser.add_argument('score', help='file name inside music_sheets/')
    parser.add_argument('data', choices=['loops', 'movement', 'compare'], help = 'types of data, loops, movement, or compare')
    parser.add_argument('--style', choices=['separate', 'together'], help='separate or together', default='separate')
    parser.add_argument('-s', '--save', action='store_true', help='save the plot as a PNG instead of showing it')
    parser.add_argument('-m', '--measures', nargs=2, type=int, metavar=('START', 'END'), help='only show these measures, e.g. --measures 30 40')
    parser.add_argument('-d', '--default', action='store_true', help='use the suggested starting points without asking')
    args = parser.parse_args()

    if (args.data, args.style) not in PLOT:
        parser.error('compare only has the separate style')

    #get file path of the music xml
    ROOT = Path(__file__).resolve().parent
    file_path = ROOT / 'music_sheets' / args.score
    piece = Piece(file_path)

    #get starting points from user input
    labels = piece.get_voice_labels()
    if args.default:
        starting_points = {key: pitch.Pitch(suggestion) for key, suggestion in piece.starting_point_suggestion}
    else:
        starting_points = ask_starting_points(piece.starting_point_suggestion, labels)

    #get data
    R = piece.get_R(starting_points)
    loops = piece.get_loops(R)

    #getting the only measures
    if args.measures is not None:
        start, end = args.measures
        if start > end:
            parser.error('ending measure must be larger than starting measure, e.g. 30, 40')
        keep = [start <= measure <= end for measure, offset in R.index]
        R = R[keep]
        loops = loops[keep]


    fig = PLOT[(args.data, args.style)](R.rename(columns=labels), loops.rename(columns=labels), piece.bar_lengths)
    if args.save:
        plots_dir = ROOT / 'plots'
        plots_dir.mkdir(exist_ok=True)
        if args.measures is not None:
            fig.savefig(plots_dir / f'{Path(args.score).stem}_{args.data}_{args.style}_{start}_to_{end}.png')  
        else:  
            fig.savefig(plots_dir / f'{Path(args.score).stem}_{args.data}_{args.style}.png')    
        print(f'figure has been saved to {Path(args.score).stem}_{args.data}_{args.style}.png')
    else:
        plt.show()

if __name__ == '__main__':
    main()