# Embers & Embraces

Clothed, wholesome cuddling for you and the partner you choose, with a live
view in the menu that shows both bodies and lets you adjust them while the game runs.
Skyrim SE and AE. One light plugin (no load order slot), no Nemesis, FNIS or Pandora.

> **Status:** builds and passes its offline tests, but has not been played yet. Keep a save from
> before you install it.

## Needs

- [SKSE64](https://skse.silverlock.org/)
- [Address Library for SKSE Plugins](https://www.nexusmods.com/skyrimspecialedition/mods/32444)
- SKSE Menu Framework (for the menu; the key works without it)
- The latest [Microsoft Visual C++ Redistributable (x64)](https://aka.ms/vs/17/release/vc_redist.x64.exe)

Install the zip with MO2 or Vortex like any other mod.

## Using it

| When | What to do |
| --- | --- |
| **In a bed or bedroll** | Just lie down. The animation starts by itself once you both have, and plays until you get up. A partner who is only standing nearby joins you after a few seconds. Choosing *spoon* at a bedroll works too. |
| **They are sitting** | Press **K** and pick *"Is there room for me?"* You settle into their lap and they keep their seat. |
| **Anywhere else** | Press **K** to start with the partner you are looking at, or the nearest, or open the menu to pick an animation, a partner and a place. Press **K** again to stop. |

The menu (in SKSE Menu Framework, under **Embers & Embraces**) has three pages:

- **Partners**: everyone you have chosen. Each has their own bedtime animation, side of the bed, and distance from
  you, shown on two figures as you change it. These settings go by name and apply in every save.
- **Pose editor**: the live view. Drag empty space to turn it, scroll to zoom, and drag a hand, foot or hip to move
  it. Click any other joint to bring up its sliders. **Save** keeps your adjustments for that partner; **Save as new
  animation** adds a new one to the list.
- **Settings**: the key, which animation plays in bed, names that are always partners, and so on. If anyone ends up
  unable to move, use *Everyone is stuck: let us go*.

Everyone is shown and posed at their real height, and hands are moved to land in the right place when one of you is shorter.

Lying down has to be something you can see: the game's own beds only open the sleep menu, so use a mod that
makes you get in (such as Go to Bed).

Kaidan - Immersive Features is supported directly, including its outdoor tent, which goes straight to
spooning without asking. Other bedroll mods are recognised by the word *spoon* on a button in a normal
message box; change the word in Settings if yours says something else. Either way the animation starts
once both of you are lying down, and matches the side your follower is on. Press **K** in bed to go
back to the other mod's animation, and again to return.

## Choosing partners

You start with a spell called **Snuggle Partner** (illusion, free, either hand). Cast it while looking at
someone to make them your partner; cast it on them again to undo it. You can have several, and each save
remembers its own. The **Partners** page does the same; **Settings** can list names that are always partners or count every follower. Nobody else is ever picked. Adjustments are kept separately for each partner.

Everyone involved has to be an adult, alive, out of combat and not hostile. Child races are refused.

## Animations

They are JSON files in `SKSE/Plugins/EmbersAndEmbraces/poses`. Each has two people, one rotation per
joint, and small repeating movements such as breathing.

## For developers

- `src/Pose.*`, `Figure.*`, `LiveView.h`: no game code; tested by `tests/run.sh`
- `src/Scene.*`: everything that touches the game; `src/Menu.cpp`: the menu
- `tools/solve_poses.py`: works out the poses from contact, joint limits and body shape
  (`lap_sit` was finished by hand, and `fireside` is from an earlier run: solving them again changes them)
- `tools/make_plugin.py`: writes the plugin with the partner spell
- `tools/make_mannequins.py`: builds the figures; `tools/preview.cpp`: draws every pose

GitHub Actions builds the DLL (see `.github/workflows/embers-and-embraces.yml`).

## Licences

This folder is GPL-3.0-or-later (`LICENSE`), because it links
[CommonLibSSE-NG](https://github.com/alandtse/CommonLibVR). The figures come from
[MakeHuman](https://github.com/makehumancommunity/makehuman)'s CC0 base mesh.
SKSE Menu Framework's header and nlohmann/json are MIT (`extern/`).
