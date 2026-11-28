# AI-Math-Notes: The Cambridge-Malevich Universal Whiteboard

A desktop whiteboard app, built with PyQt5, where you draw or type on a canvas and an OpenAI model responds on the canvas: solving handwritten equations, interpreting sketches, translating, suggesting words, assessing written English and building magic squares.

This project began as a fork of [AI Math Notes](https://github.com/ayushpai/AI-Math-Notes) by Ayush Pai, a Tkinter app that solves handwritten equations. It has since been rewritten with a PyQt5 interface and a set of additional functions.

---

## Functions

Choose a function with its button, then draw or type on the canvas and press **Submit**. In typing mode, Enter also submits.

### Drawing functions

Draw with the mouse.

| Function | What happens | Model |
|---|---|---|
| **Solve Math Equation** | Write an equation ending in `=`. The answer is written onto the canvas. | `gpt-4o` |
| **Interpret Image** | Draw a simple sketch. The model describes what it thinks it shows. | `gpt-4o` |
| **Magic Square** | Write an odd number. The app builds a magic square of that order, so that every row, column and diagonal has the same total. Hover over a cell to highlight its row and column and show that total. | `gpt-4o` reads the number; the square is calculated locally |

### Typing functions

Type with the keyboard.

| Function | What happens | Model |
|---|---|---|
| **Translate to French** | Type a phrase. Its French translation is written onto the canvas. | `gpt-4` |
| **Suggest Next Word** | Type a phrase. The model suggests the next word. | `gpt-4` |
| **Assess English** | A painting, Gainsborough's *Mr and Mrs Andrews*, is shown. Describe it in English. The model gives gentle, detailed feedback and, where possible, a CEFR level. | `gpt-4` |

### Choosing which functions appear

The `SUBSCRIPTION` environment variable controls which function buttons are shown:

| `SUBSCRIPTION` | Buttons shown |
|---|---|
| Not set, or below 100 | **Submit** and **Clear** only. **Solve Math Equation** is used by default. |
| 100 or more | Adds **Suggest Next Word** and **Solve Math Equation** |
| 200 or more | Adds **Translate to French** and **Interpret Image** |
| 300 or more | Adds **Magic Square** and **Assess English** |

---

## Setup

Requires Python 3.

```bash
pip install PyQt5 pillow "openai<1.0"
```

The app uses the pre-1.0 OpenAI Python interface (`openai.ChatCompletion`), so `openai` must be a version below 1.0.

Set your OpenAI API key and the subscription level:

```bash
export OPENAI_KEY="your-openai-api-key"
export SUBSCRIPTION=300
```

## Running it

Run from this folder, because the app loads its images and writes `canvas_image.png` using relative paths:

```bash
python3 main.py
```

To check that your API key works before starting the app, run:

```bash
python3 testing.py
```

This lists the models available to your key and sends a short test prompt.

---

## Files

| Path | Contents |
|---|---|
| `main.py` | The application |
| `UPDATED.py` | An earlier version of the app, with a drop-down menu for four functions |
| `testing.py` | OpenAI connection check |
| `func_calculate/` | Magic square maths: the number series, the magic constant `n(n² + 1) / 2` and the square itself, built with the Siamese method for odd orders |
| `func_output/magic_square.py` | The PyQt5 widget that displays the magic square, with row and column highlighting |
| `func_input/`, `func_validation/` | Input and validation helpers for the magic square, using a small result-object pattern. They are not used by `main.py`. |
| `andrews.png` | The painting shown for **Assess English** |
| `canvas_image.png` | The most recent canvas snapshot, overwritten on each **Submit** |
| `imagenet_classes.txt`, `preprocessed_image.png` | Not used by the current code |

---

## Licence

MIT. See [LICENSE](LICENSE), which retains the copyright notice of the original AI Math Notes project.
