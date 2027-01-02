# The cabin

`cabin4f.py` is the full model (Blender Python). The scripts in `game/` turn it into Skyrim files. Run them from `game/`, in this order:

1. `tex.py`: makes the textures
2. `ftex.py`, `build.py` and `furn.py`: fabrics and fur, then the house and furniture meshes with shading baked in (`place.py` says where the furniture goes)
3. `make.py`: writes the meshes, collision and the test plugin to `out/`
4. `test.py`: walks a pretend player through every room and reads the files back
5. `chk.py`: reads the collision with PyFFI, expected in `../pf`
6. `view.py <letters>`: pictures of the finished game pieces

Needs `bpy`, `numpy`, `scipy`, `Pillow`, `etcpak`, `texture2ddecoder` and `PyFFI`.

The plugin is a small flat test area (`coc HearthHoldCabin`). It has not been tried in the game yet. The real place will be the forest near Dawnstar.
The ground under the bath must be hollowed out wherever the cabin goes, because the pool is lower than the snow.
