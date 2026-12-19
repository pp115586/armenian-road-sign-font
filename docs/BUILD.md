# Building ARSF

Use Python 3.10 or newer from the repository root.

```sh
python -m pip install -r requirements.txt
python src/build.py
```

The build reads the upstream font in src/base.otf. Edit src/outlines.txt and src/signs.txt. Each row contains a character, drawing width and SVG path. Sign rows also include advance width before drawing width. The cap height is 20 cells. The build replaces the generated fonts, SVG files and size table. It checks Armenian coverage and bounding-box clearance across 6,889 pairs of independently drawn Armenian characters. The U+2024, U+0589 and U+055A punctuation aliases reuse the upstream period, colon and apostrophe outlines and metrics; all three mappings and their rasterized forms are checked in each output font.

## Sizing

Cap height is 1500 units per 2002 em. For cap height H in mm, set the point size to H × 2002 / 1500 × 72 / 25.4. At 100 mm use 378.33 pt. Print at actual size and measure a flat capital such as H. Rounded letters can extend beyond this line. The table assumes zero additional tracking. No pair kerning was added.

The specimen is a lettering demonstration. Local engineering review is required to establish conformity for a specific project.
