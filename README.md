# Dog Years

A small desktop app that converts a dog's birthdate into its age in dog years,
using the epigenetic-clock formula from
[this 2019 research](https://www.npr.org/2019/12/07/785804873/a-new-way-to-calculate-your-dogs-age):

```
dog_age = 16 * ln(human_age) + 31
```

The old "multiply by seven" rule is wrong — dogs age very fast at first, then
much more slowly.

![Dog Years](screen.png)

Pick a birthdate, press **Show** for the human age, dog age and development
stage (Juvenile / Adolescent / Mature / Senior), then **Graph** to plot the dog
on the aging curve.

## Running it

```bash
uv sync
uv run main.py     # or: uv run flet run   (hot reload)
```

## Development

```bash
uv run pytest         # age math
uv run ruff check .
uv run ruff format .
```

| File | What's in it |
| --- | --- |
| `main.py` | Flet UI, chart, keyboard shortcuts |
| `dog_age.py` | the age math, no UI |
| `test_dog_age.py` | tests for the above |
| `assets/` | window icon, Help and About text |

## Keyboard shortcuts

| Key | Action |
| --- | --- |
| `Enter` | Show |
| `F12` / `Ctrl-G` | Graph |
| `Delete` | Clear |
| `F1` | Help |
| `F2` | About |
| `Esc` / `F4` | Exit |

## History

Written in 2021 as one of my first Python projects, using PySimpleGUI and later
FreeSimpleGUI, with the graph saved to a PNG and reopened in a second window.
Rebuilt in 2026 on [Flet](https://flet.dev) 0.86 with the chart drawn inline by
`flet-charts`, and managed with [uv](https://docs.astral.sh/uv/).
