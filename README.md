# Candy Crush-like Game

A simple match-3 puzzle game built with Python and Pygame.

![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)
![Pygame](https://img.shields.io/badge/Pygame-2.0+-green.svg)

## Features

- 8x8 grid of colorful candies
- Smooth swapping animations
- Disappearing animations (shrink and fade)
- Match detection (3+ in a row/column)
- Gravity system - candies fall to fill gaps
- Auto-refill from above
- Cascade matches - chain reactions
- Score tracking

## Installation

1. Clone the repository:
```bash
git clone https://github.com/eikocode/candy-like.git
cd candy-like
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the game:
```bash
python candy_crush.py
```

## Controls

| Key/Action | Description |
|------------|-------------|
| Left Click | Select a candy |
| Left Click (adjacent) | Swap candies |
| R | Reset game |
| ESC | Quit |

## How to Play

1. Click on a candy to select it (highlighted with white border)
2. Click on an adjacent candy to swap them
3. Match 3 or more candies of the same color in a row or column
4. Matched candies disappear and new ones fall from above
5. Create chain reactions for bonus points!

## Requirements

- Python 3.7+
- Pygame 2.0+

## License

MIT License
