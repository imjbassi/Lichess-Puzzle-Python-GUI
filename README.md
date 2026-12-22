# Lichess Puzzle GUI in Python

<sup>This was a project I worked on entirely on my Mac, getting libraries and everything to work to prove I can work Python on this machine was the main goal.</sup>

The Chess Puzzle App is a simple interactive application built using Python and the Tkinter library that lets you browse and step through puzzles from the Lichess puzzle database, right from your desktop.

<p align="center">
  <img src="https://raw.githubusercontent.com/imjbassi/Lichess-Puzzle-Python-GUI/main/Images/GUI%20Screenshot.png" width="320">
</p>

## Introduction
This Python program loads chess puzzles from a CSV file, displays them on a graphical chessboard using tkinter, and enables users to navigate through moves using "Next" and "Previous" buttons. It's a handy tool for practicing and improving chess tactics.

## Features
- Loads chess puzzles from the [Lichess puzzle database](https://database.lichess.org/#puzzles) (CSV format).
- Renders the board with `python-chess` + `cairosvg`, so it looks like the real thing.
- Step forward/backward through a puzzle's solution move-by-move.
- Shows puzzle **rating** and **themes** (e.g. `mateIn2`, `fork`, `endgame`) for each puzzle.
- Tracks how many puzzles you've seen vs. completed in the session.
- Picks a new random puzzle at the click of a button.
- Shows whose move it is (White/Black) and prints the FEN to the console for reference.
- Graceful error message if the puzzle CSV is missing, instead of a crash.

## How it works

```mermaid
flowchart TD
    A[lichess_db_puzzle.csv] -->|pandas.read_csv| B[ChessPuzzleApp]
    B -->|pick_random_puzzle| C[Random puzzle row: FEN + Moves + Rating + Themes]
    C --> D[chess.Board from FEN]
    D -->|chess.svg.board| E[SVG board]
    E -->|cairosvg.svg2png| F[PNG bytes]
    F -->|ImageTk.PhotoImage| G[Tkinter Canvas]
    G --> H{User clicks}
    H -->|Next Move| I[Push next UCI move onto board]
    H -->|Previous Move| J[Pop back one move]
    H -->|New Puzzle| C
    I --> D
    J --> D
```

## Project structure

```mermaid
graph LR
    subgraph Repo
        A[chess_puzzle_app.py]
        B[requirements.txt]
        C[lichess_db_puzzle.csv <br/><i>you provide this</i>]
        D[Images/]
    end
    A -->|reads| C
    A -->|depends on| B
```

## Installation
1. Clone this repository to your local machine:
   ```bash
   git clone https://github.com/imjbassi/Lichess-Puzzle-Python-GUI.git
   cd Lichess-Puzzle-Python-GUI
   ```
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Download the puzzle database from [database.lichess.org/#puzzles](https://database.lichess.org/#puzzles) and decompress it:
   - macOS: `brew install zstd` then `zstd -d lichess_db_puzzle.csv.zst`
   - Windows: install [zstd](https://github.com/facebook/zstd/releases) or use 7-Zip to extract it
   - Puzzles are formatted as standard CSV with the fields: `PuzzleId,FEN,Moves,Rating,RatingDeviation,Popularity,NbPlays,Themes,GameUrl,OpeningTags`
4. Place the extracted `lichess_db_puzzle.csv` in the project folder (or update `CSV_FILE` at the top of `chess_puzzle_app.py`).

   <img src="https://raw.githubusercontent.com/imjbassi/Lichess-Puzzle-Python-GUI/main/Images/LichessPuzzleDB.png" width="400">

## Usage
Run the app:
```bash
python chess_puzzle_app.py
```

Use **Next >>** / **<< Previous** to step through the puzzle's solution moves (the board is always drawn from White's side). The rating, themes, and whose turn it is are shown above the board, and the FEN is printed to the console for every new puzzle:

<img src="https://raw.githubusercontent.com/imjbassi/Lichess-Puzzle-Python-GUI/main/Images/Terminal%20Example.png" width="400">

Click **New Puzzle** at any time to load a different random puzzle from the database.

## Code
<img src="https://raw.githubusercontent.com/imjbassi/Lichess-Puzzle-Python-GUI/main/Images/ChessPY.png" width="500">

## Troubleshooting

### macOS
If you hit trouble with `cairocffi` or `cairosvg`:
- `brew install cairo`
- `conda install -c conda-forge cairocffi` (this ultimately worked for me)
- `pip install zstandard` if you see `ImportError: Missing optional dependency 'zstandard'`
- `chmod +x lichess_db_puzzle.csv` if you see `zsh: permission denied: lichess_db_puzzle.csv`

### Windows
`cairosvg` depends on the Cairo graphics library, and you may see an error that `cairo-2` (or a variant) can't be found. To fix it:
1. Install GTK for Windows Runtime via [MSYS2](https://www.gtk.org/docs/installations/windows/#using-gtk-from-msys2-packages).
2. Add its `bin` directory to your system `PATH` environment variable.
3. Restart your terminal and re-run `pip install -r requirements.txt`.

### CSV not found
If the app can't find `lichess_db_puzzle.csv`, it now shows a popup instead of crashing — just double check the file is extracted and sitting next to `chess_puzzle_app.py`, or update the `CSV_FILE` constant.

## License
See [LICENSE](LICENSE).
