# Winter cover for the Dometic SlimTower upper grille

Unofficial printable model of Dometic part A0030475L, 400 x 220 x 4 mm.

Viewer and downloads: https://wimvdputten.github.io/dometic-slimtower-winterafdekkap/

## Change a dimension

The hole positions come from a product photo. Measure your grille first.

1. Install build123d:
   ```
   python3 -m venv .venv && .venv/bin/pip install build123d
   ```
2. Change the values at the top of [`cover.py`](cover.py).
3. Write the STL and STEP files:
   ```
   .venv/bin/python cover.py
   ```

## Print

1. Put the flat outer face on the bed. The channels print as 14 to 16 mm bridges without support.
2. Use ASA or PETG.
3. For `cover-half-left` and `cover-half-right`: glue the seam, then glue `cover-seam-strap` over the seam on the inner face, between the channels.

## LS 230 cover

[`ls230/`](ls230/) holds a model of Dometic part 289055900 for the LS 230 grille. The outline of 360 x 290 mm is a catalogue value. The other dimensions are estimates from product photos.

Viewer: https://wimvdputten.github.io/dometic-slimtower-winterafdekkap/ls230/
