# The cabin

`cabin4f.py` is the full model (Blender Python). The scripts in `game/` turn it into Skyrim files. Run them from `game/`, in this order:

1. `tex.py`: makes the textures
2. `ftex.py`, `build.py` and `furn.py`: fabrics and fur, then the house and furniture meshes with shading baked in (`place.py` says where the furniture goes)
3. `make.py`: writes the meshes, collision and the test plugin to `out/`
4. `test.py`: walks a pretend player through every room and reads the files back
5. `chk.py`: reads the collision with PyFFI, expected in `../pf`
6. `view.py <letters>`: pictures of the finished game pieces

Needs `bpy`, `numpy`, `scipy`, `Pillow`, `etcpak`, `texture2ddecoder` and `PyFFI`.

The house stands in Skyrim's own world, in the forest near Dawnstar (cell 4,20), with no loading screen. Only the hideout is a separate room.

- `site_.py`: levels the ground, digs the pond, picks which trees go and where new ones grow. It needs the original ground and walking map of that cell in `../land/land.pkl`. That is game data, so it is not in this repository.
- `works.py`: what you can sit on, sleep in, craft at and open.
- `nav.py`: the walking maps for followers.
- Wood, stone, snow and dirt use Skyrim's own textures. They are only pointed at, not included.

Version 0.21 has passed the checks above but has not been tried in the game yet.
