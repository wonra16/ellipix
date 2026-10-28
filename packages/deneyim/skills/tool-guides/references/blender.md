# Blender (3D through the Blender MCP add-on)

The add-on runs code inside the person's open Blender. It can change or lose their scene.

## Right order
1. Ask the person to save the file first (or save a copy yourself if the tool allows), then read the scene info.
2. Read before you write: object info for what you will touch.
3. Change in small steps; after each step take a viewport screenshot and look at it.
4. Assets (models, textures, HDRIs) from the asset tools the server offers; check each asset's licence (CC0 is safest) and note it.
5. Render a small preview (low samples, small size) before a full render; say how long the full one will take.

## Traps
- Running code: keep it short, one job per call, no file deletion, no network calls from inside Blender.
- Scale and units: check the scene unit before you place objects.
- AI-made 3D models need a look from every side before they are used; holes and odd topology are common.
- A long render blocks Blender: tell the person before you start it.
