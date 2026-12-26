# Go Deep for Minecraft

Go Deep blocks, sounds and textures in Minecraft 26.3 (Fabric). Unofficial fan project, vibecoded.

![The 50 blocks added in 1.14.0](new-blocks.png)

## Testing: Go Deep shader

![Test renders of the shader](shader/preview.png)

A remake of Go Deep's look for Iris. The sky, fog and light colors are from Go Deep 0.1.7. The shader code is new, because the game's own is not in the export. The picture is from a test scene, not from Minecraft. **Not tested in Minecraft yet.**

1. Install Iris and Sodium for Minecraft 26.3.
2. Put `releases/GoDeep-Shader.zip` in your `shaderpacks` folder without unzipping it.
3. In game: Options > Video Settings > Shader Packs, then pick it and press Apply.

Fog, brightness, shine, shadows and cave colors can be changed in the pack's settings. If it fails to load, send `logs/latest.log`.

## Install

1. Install Fabric Loader 0.20.1 or newer and Fabric API for Minecraft 26.3.
2. Put `releases/yeepmod-1.14.1.jar` in your `mods` folder.
3. Optional: put `releases/GoDeep-Textures-26.3-CTM-v3.zip` in your `resourcepacks` folder.

## New in 1.14.0

- 50 more Go Deep blocks
- Go Deep hit and break sounds
- All five crafting tables open a crafting grid
- 471 recipes (made up for Minecraft, not Go Deep's own)
- Right-click a boomshroom and it blows up, without breaking blocks

1.14.1 fixes a crash when placing a Go Deep torch, wall torch or campfire. Do not use 1.14.0.

## What's here

- `releases/`: the mod and the texture pack
- `src/`: Java code added in 1.14.0. The older classes are only in the jar.
- `tools/`: scripts that converted the models and built the jar. Their file paths are from the machine that ran them, so change those first.
