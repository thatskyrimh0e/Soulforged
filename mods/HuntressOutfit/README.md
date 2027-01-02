# Huntress Outfit

Six light-armour pieces for Skyrim SE/AE, built from code: bodice, corset with a ripped skirt, panties, thigh harness, strappy thigh-high block-heel boots and a fang choker. None uses the body slot. The skirt, feathers and pendants move with FSMP. RaceMenu reads the heel height from the boots.

- `outfit.py` shapes the pieces on the measured body, `otex.py` paints the pictures
- `build.py` ties every point to the wearer's bones and writes the NIFs (both weights) and physics files; `gtex.py` writes the DDS files; `esp.py` the plugin
- `chk.py` reads the finished files back and tests them; `pose.py` and `pview.py` bend and draw them
- `all.sh` runs the lot

**Not in this repository:** the body measurements (`nyx.pkl`, `hips.pkl`, `neck.json`). They come from a CBBE 3BA body, so check its permissions before any public release. Status: 0.5, not yet tried in game.
