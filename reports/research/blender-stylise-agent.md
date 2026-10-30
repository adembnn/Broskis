# Stylised environments built by an agent through Blender MCP

**Decision this unblocks:** how an agent should drive Blender (MCP for Blender: `execute_blender_code`, `look`, `get_scene_info`, `search_assets`/`import_asset`, `generate_3d`) to build the cartoon high-school gym arena (Fall Guys / Party Animals look) without falling back to raw boxes, flat colours and an empty floor.
**Constraint from our stack:** the arena ships as GLB to Three.js. What survives export is geometry, normals, vertex colours and base-colour textures. Toon bands and outlines must be rebuilt in the engine (`MeshToonMaterial` with a gradient map, plus an inverted hull or `OutlineEffect`). The Blender toon shader is only a **preview** that has to match the engine. Same rule as R13 (bake AO into vertex colours, shared atlas, headless scripts as the canonical build) [S20][S14][S15].
Numbers marked *(start)* are our starting values, to tune by looking at screenshots. The rest comes from the cited sources.

## 1. Top 10 techniques, ranked by impact on looks

### 1. Bevel everything, then fix shading with weighted normals (biggest single win)
A raw cube catches no light on its edges, so it reads as "programmer art". A bevel adds a strip of real geometry that carries the edge highlight. Weighted normals keep the big faces flat and push the shading transition into that strip [S8][S9]. Size the bevel from object scale and camera distance: a bevel smaller than a pixel does nothing [S8].
- Chunky toy look *(start)*: bevel width = **8–15 % of the object's smallest dimension**, **3–4 segments**, profile 0.5. Hard-surface realism uses 1–2 %, which is far too thin for Fall Guys.
- Small props, or parts the camera sees from far away: 1–2 segments are enough [S8][S11].
- **Apply scale before beveling.** The width is measured in local space, so a cube scaled to (4, 0.2, 1) gets distorted bevels.
```python
import bpy, math
def chunk(obj, width=0.06, seg=3, angle=30):
    bpy.context.view_layer.objects.active = obj; obj.select_set(True)
    bpy.ops.object.transform_apply(scale=True)
    b = obj.modifiers.new("Bevel", 'BEVEL')
    b.width, b.segments, b.limit_method = width, seg, 'ANGLE'
    b.angle_limit = math.radians(angle); b.harden_normals = True
    wn = obj.modifiers.new("WNormal", 'WEIGHTED_NORMAL'); wn.keep_sharp = True
    bpy.ops.object.shade_smooth()          # 4.1+: no mesh.use_auto_smooth any more
```
`use_auto_smooth` was removed in Blender 4.1. Old snippets that set it crash, so use shade smooth plus custom normals, or "Smooth by Angle" [S12][S13].

### 2. Soft "vinyl toy" forms: Bevel → Subdivision for rounded hero props
For soft props (crash mats, balls, the vaulting horse, the mascot), stack a low bevel (1–2 segments) under a Subdivision Surface at level 2. You get pillowy shapes from a 6-face box. The Fall Guys stylised-vehicle workflow is subdivision plus bevel modifiers for support edges, and its author reports that "flat sides felt wrong; round immediately felt right" [S16]. Fall Guys art is driven by *vinyl-toy materials* and food-flavoured palettes [S17][S19].
```python
s = obj.modifiers.new("Sub", 'SUBSURF'); s.levels = s.render_levels = 2   # after Bevel in the stack
```
Keep the triangle budget: 2 subdivision levels multiply faces by 16. Apply the modifiers and check the count before export (R13 budget).

### 3. Exaggerate proportions and break straight lines
Block the silhouette first and judge it from the player's distance: if the big shape does not read, detail will not save it [S11]. For the toy look *(start)*:
- legs and frames 1.5–2× thicker than real;
- tops slightly larger than their bases;
- 1–3° random tilt on repeated items (benches, cones, lockers);
- a `SIMPLE_DEFORM` with `TAPER` at 0.1–0.2 on tall pieces (lockers, hoop posts).

```python
d = obj.modifiers.new("Taper", 'SIMPLE_DEFORM'); d.deform_method = 'TAPER'; d.factor = 0.15
obj.rotation_euler.z += math.radians(random.uniform(-2, 2))
```

### 4. Colour by palette atlas, not by 40 flat materials
Kenney and KayKit models carry UVs that point into one small texture holding every colour of the pack. Gradients inside that texture add shading or darker details "for free", and swapping the texture recolours the whole kit [S5][S6]. A 16×16 or 32×32 palette keeps everything in a single batch [S7].
Do it in bpy:
1. Make one image with swatch cells (light→dark gradient per hue).
2. For each face group, collapse its UVs onto a cell. Use the top of the cell for upward faces and the bottom for downward faces, which gives a cheap baked top-light.
```python
def paint_faces(obj, cell_uv, faces=None):        # cell_uv=(u,v) centre of a swatch
    uv = obj.data.uv_layers.active or obj.data.uv_layers.new()
    for p in obj.data.polygons:
        if faces is None or p.index in faces:
            v = cell_uv[1] + 0.4/16 * p.normal.z       # up-facing = lighter end of gradient
            for li in p.loop_indices: uv.data[li].uv = (cell_uv[0], v)
```
Do not compress the atlas: it causes colour banding [S6].

### 5. Value variation inside every colour: baked AO in vertex colours
Flat colours look "empty" because every face of a colour has the same value. Baking ambient occlusion into a colour attribute darkens contact zones (under bleachers, mat seams, wall–floor joins). It exports to glTF, and the toon material multiplies it with the base colour [S21][S22][S23]. It needs a little geometry density (bevels help) and works best with a ground plane present [S23]. Cycles can bake straight to a colour attribute [S22].
```python
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 64
me = obj.data; ca = me.color_attributes.new("AO", 'BYTE_COLOR', 'CORNER')
me.color_attributes.active_color = ca
bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
```
R13 goes further with an EMIT bake: AO + top light + hue ramp + edge into the atlas.

### 6. Toon shading preview: Shader-to-RGB → constant ColorRamp
Recipe:
- Diffuse BSDF → Shader to RGB → ColorRamp, interpolation `CONSTANT`, step at about 0.5 (two tones) [S1][S2][S3].
- Add a third stop near 0.85 for a soft highlight band (the "vinyl" sheen).
- Multiply by the base colour or the atlas, so shadow tones are hue-shifted instead of grey.
- For key / fill / rim control, separate the RGB channels of coloured lights [S27][S28].

The node is **Eevee-only** [S24] and is not exported. Match it in Three.js with a 3-step `gradientMap` (NearestFilter) [S26].
```python
def toon_mat(name, base=(0.9,0.3,0.2,1), shadow=(0.45,0.25,0.5,1)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    dif, s2r, ramp = nt.nodes.new('ShaderNodeBsdfDiffuse'), nt.nodes.new('ShaderNodeShaderToRGB'), nt.nodes.new('ShaderNodeValToRGB')
    mul, out = nt.nodes.new('ShaderNodeMix'), nt.nodes.new('ShaderNodeOutputMaterial')
    mul.data_type, mul.blend_type = 'RGBA', 'MULTIPLY'; mul.inputs[0].default_value = 1
    ramp.color_ramp.interpolation = 'CONSTANT'
    e = ramp.color_ramp.elements; e[0].color = shadow; e[1].position = 0.45; e[1].color = (1,1,1,1)
    hi = e.new(0.85); hi.color = (1.15,1.15,1.15,1)
    nt.links.new(dif.outputs[0], s2r.inputs[0]); nt.links.new(s2r.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], mul.inputs[6]); mul.inputs[7].default_value = base
    nt.links.new(mul.outputs[2], out.inputs[0]); return m
```

### 7. Thick dark outlines: inverted hull via Solidify
Recipe [S1][S2][S4]:
- second material: black or very dark hue Emission, `use_backface_culling = True`;
- Solidify modifier with `use_flip_normals = True` and `material_offset` pointing to that material;
- thickness starting value: about 0.5 % of object size in the tutorial (0.01 on a Suzanne about 2 m wide) [S2]. For "thick" Fall Guys lines *(start)*, use **1–2 % of the object's bounding-box diagonal**, thinner on small props;
- paint a vertex group to thin it where it looks odd [S4].

In engine:
- push the hull out along *smoothed* normals, otherwise hard-edged models tear at the corners [S15];
- pixel-constant width holds at every distance [S15];
- Three.js `OutlineEffect` default thickness is 0.003 [S14].

Use a dark *tinted* colour rather than pure black on warm props.
```python
s = obj.modifiers.new("Outline", 'SOLIDIFY'); s.thickness = 0.015 * max(obj.dimensions)
s.offset = 1; s.use_flip_normals = True; s.use_rim = False; s.material_offset = len(obj.data.materials)
obj.data.materials.append(outline_mat)   # emission dark, use_backface_culling=True
```

### 8. Lighting: one clear key, coloured fill, rim, Standard view transform
Setup [S27]:
1. **Key** defines the form, **fill** lifts the shadows, **rim** separates silhouettes.
2. Pick one temperature relation (warm key + cool fill) and keep the fill weaker than the key.
3. Check the shot in **grayscale**. If it is muddy, the fill is too strong or the two temperatures are too close.

Fall Guys level art uses rim lighting and strict colour rules [S17]. Boon & Pimento lit Eevee sets with a low HDRI for bounce, a few very soft spots for a GI look, and dark gradients to push focus [S29].

For the gym *(start)*:
- warm Sun as key, strength 3, angle 5–10° for soft shadows;
- 2–4 large Area lights shaped like ceiling light panels, cool white;
- World colour a low cool blue as fill;
- one rim behind the fighting area.

Colour management: set `view_transform = 'Standard'`. AgX and Filmic compress saturated colours, which kills the candy palette [S30].

### 9. Kitbash and reuse: helper library + linked duplicates
Build each prop **once** as a function (`make_bench()`, `make_locker(n)`, `make_hoop()`), then place **linked duplicates** (`obj.copy()` sharing `obj.data`). A fix then lands everywhere, and the glTF stays small. The AI-agent guides all say the same: start from real assets and direct the scene, rather than modelling everything from zero [S31][S10]. Poly Pizza is the add-on's recommended source for stylised low-poly game models (single light GLBs); Sketchfab is heavier [S10]. Imported assets must be restyled: re-palette, re-bevel, outline. Otherwise styles clash.

### 10. Fill the space: three sizes of detail, scattered with intent
Emptiness is the second cause of "ugly". Dress the gym in three scales:
- **Large** (bleachers, wall pads, hoop and backboard, scoreboard, stage curtain);
- **medium** (benches, lockers, crash mats, ball carts, pennant bunting, banners);
- **small** (balls, cones, water bottles, towels, a mop, posters, floor court lines).

Scatter small items in clusters near walls and props, never evenly. Use a seeded Python loop (reproducible) or Geometry Nodes. Floor court lines and wall stripes are cheap atlas cells that add more readability than geometry. Fall Guys separates interactive from decorative elements with a colour and pattern system [S18]. Do the same: hazards and pickups get a reserved hue.

## 2. Agent workflow that works
1. **Inspect first.** Run `get_scene_info` and `get_addon_status`, then report objects, camera and materials before changing anything [S32]. Save a `.blend` early.
2. **Lock the look.** Before any mesh: 2–3 reference images, a palette (atlas cells), and the game camera (height, FOV, distance). Write one sentence for mood and one for gameplay readability [S27]. Recommended skill: blocking without a locked look is a "stop" condition [S33].
3. **Block the whole arena with primitives** at true scale (floor, walls, bleachers, hoops, fight zone). Then `look` from the **game camera**. Judge only silhouette and composition [S33][S32].
4. **One hero prop at a time** (bleachers first, then hoop, mats), each built by a reusable function with bevel / weighted normals / outline. After each one, `look` with `angles` (multi-view sheet) in `solid`, then `material`. The gallery and README advise one object at a time and splitting complex work into small calls, since big calls time out [S10][S34].
5. **Materials:**
   - palette atlas and toon preview;
   - `look` in `rendered` mode from the game camera;
   - a **grayscale** check (convert the screenshot) for value hierarchy [S27].
6. **Light**, then `look` again. Then **dress** (technique 10), then `look` again.
7. **Judge with a fixed checklist**, not taste:
   - Does every edge catch light?
   - Is any big area a single flat value?
   - Does the silhouette read at game distance?
   - Do the fighters pop against the background (rim, value contrast)?
   - Is there an empty floor or wall quadrant?
   - Is the outline present everywhere?
   Compare side by side with the reference.
8. **Freeze into a headless script.** Once one prop or the room looks right live, have the agent write the build script that reproduces it and run `blender -b --python`. That gives re-runs, parallel agents, budget checks and a preview PNG gate. The live session is a single shared scene: two agents on port 9876 corrupt each other [S35]. Same as the R13 pipeline.
9. **Export GLB** with vertex colours, then check it **in the game** (Three.js toon material + outline) with an in-match capture. The Blender render is not the deliverable.

Naming: `ARENA_Floor`, `PROP_Bench_01`, materials `M_<name>`, collections per zone. Stable names let later prompts target objects [S33].

## 3. Pitfalls
- **Primitives left raw:** no bevel, cylinders with few faces, perfectly aligned. This is the main cause of our past results. Every helper must apply bevel and normals by default [S8][S11].
- **Bevel on unapplied scale**, which distorts the widths. Always `transform_apply(scale=True)` first.
- **Old bpy snippets:** `use_auto_smooth` / `auto_smooth_angle` are gone since 4.1, and LLMs still write them [S12][S13].
- **Trusting the Blender render:** Shader to RGB is Eevee-only and does not export. Neither do Solidify outlines unless applied, and an applied hull doubles the triangles. Decide which parts the engine rebuilds [S24][S15].
- **AgX or Filmic view transform** washing out the saturated palette. Use Standard [S30].
- **Too many materials and colours.** Stick to the atlas and keep a reserved hue for gameplay signals [S7][S18].
- **Muddy lighting:** fill too strong, or key and fill at the same temperature [S27].
- **Mixed styles from imports** (photoreal Poly Haven or Sketchfab next to toy props). Poly Haven HDRIs are fine for bounce light; their models are not [S10].
- **AI generators (`generate_3d`: Meshy, Tripo, Rodin, Hunyuan) are paid APIs.** Adem's rule: ask before using them, and never in loops [S34].
- **Giant single scripts:** they time out and cannot be debugged. Prefer small calls with a `look` between them [S34].
- **Judging from one angle:** the shot looks great as a still and bad in motion. Re-test at gameplay camera height [S27].
- **Simulated self-review:** a model saying "looks good" is not validation. Use the checklist plus the grayscale image plus Adem's eye.

## 4. Sources
- [S1] https://www.3dsecrets.com/secrets/inverted-hull-toon-outline-bnpr-blender-tutorial · [S2] https://blog.yarsalabs.com/basic-toon-shader-in-blender/
- [S3] https://bnpr.gitbook.io/bnpr/shaders/the-most-basic-npr-shaders · [S4] https://studio.blender.org/training/toon-character-workflow/5859a5da1f47427e3fe82330/
- [S5] https://www.threads.com/@kenney_nl/post/C46N2Z0sp4i · [S6] https://mastodon.gamedev.place/@kenney/112153584352738504
- [S7] https://kumokairo.github.io/posts/going-back-to-low-poly-palettes/ · [S8] https://craftpbr.com/guides/weighted-normals
- [S9] https://blender.stackexchange.com/questions/140798/what-is-the-weighted-normal-modifier-for
- [S10] https://github.com/ahujasid/blender-mcp (README: tools, Poly Pizza, limitations) · https://blendermcp.org/gallery
- [S11] https://cada-edu.com/guides/box-modelling · https://ss3d.gitbook.io/art-guide/3d/modeling/shape
- [S12] https://developer.blender.org/docs/release_notes/4.1/modeling/ · [S13] https://blender.stackexchange.com/questions/316696/attributeerror-mesh-object-has-no-attribute-use-auto-smooth
- [S14] https://threejs.org/docs/pages/OutlineEffect.html · [S15] https://polyfork.dev/threejs-shaders
- [S16] https://www.youtube.com/watch?v=kxw559A6XFk (stylised toy-car breakdown)
- [S17] https://confpad.io/conferences/develop-brighton-digital-2020/the-art-of-fall-guys-ultimate-knockout · [S18] https://www.gamespot.com/articles/fall-guys-heres-how-the-developers-make-its-levels/1100-6481433/
- [S19] https://magazine.artstation.com/2020/10/mediatonic-games-fall-guys-art-blast/
- [S20] `reports/R13-pipeline-3d-pro.md` (our pipeline: bake, atlas, headless canonical)
- [S21] https://blender.stackexchange.com/questions/91204/how-to-bake-ambient-occlusion-into-vertex-colors · [S22] https://devtalk.blender.org/t/bake-to-vertex-colors-using-cycles/7110
- [S23] https://github.com/FrandSX/sxao-blender · https://github.com/ForestKatsch/VertexOven
- [S24] https://docs.blender.org/manual/en/latest/render/eevee/limitations/nodes_support.html
- [S26] https://salivity.github.io/three.js/article/three-js-cel-shading-with-mesh-toon-material
- [S27] https://gamineai.com/courses/build-stylized-3d-environment-art-blender/lessons/lesson-9-lighting-pass-stylized-scenes-blender
- [S28] https://www.patreon.com/Rakenval/posts/toon-shader-rgb-154012539 · https://blender.tekriss.com/blender-tutorial-how-to-make-a-toon-shader-part-1/
- [S29] https://blenderartists.org/t/boon-pimento-cartoon-series-made-with-blender/1275472?page=4
- [S30] https://docs.blender.org/manual/en/latest/render/color_management.html (view transforms; Standard = no tone curve)
- [S31] https://app.therundown.ai/guides/how-to-3d-model-anything-with-claude-blender · [S32] https://fable5.app/stories/blender-workflow
- [S33] https://www.agints.com/skills/blender-mcp-scene.html · [S35] https://sumguy.com/blender-mcp-vs-headless-bpy/
- [S34] https://github.com/ahujasid/blender-mcp#limitations--security-considerations
