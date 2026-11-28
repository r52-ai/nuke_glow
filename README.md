# Controlled Glow for Nuke

**0.1.0-alpha.1** is an artist-controlled glow for scene-linear images. Shape the bright core, the light between nearby filaments, and the faint halo independently. The package contains one gizmo built from native Nuke nodes. The aura treatment lives in an example comp.

![Graded aura, three-pass composite, and the individual core, inner and outer passes](examples/assets/aura_breakdown.jpg)

Frame 1175 from Richard Weeks' aura render. The panels use the same exposure and view. This is an independent visual reference. Nuke's Gaussian kernel can give a different falloff.

## Install in Nuke Indie or Nuke

1. Unzip the release into a folder called `nuke_glow`, or use your Git checkout. Confirm that `ControlledGlow.gizmo` and the supplied `menu.py` sit together directly inside that folder.
2. Open your personal `.nuke/init.py`. On Windows this is usually `%USERPROFILE%\.nuke\init.py`. Create the file if needed and append the two lines below, replacing `{source_folder}` with the full path to the folder on your computer that contains `ControlledGlow.gizmo` and `menu.py`.

   ```python
   import nuke
   nuke.pluginAddPath(r"{source_folder}")
   ```

3. Restart Nuke. In the Node Graph press **Tab**, type **Controlled Glow**, and press **Enter**. The node is also under **R52 → Controlled Glow**. Install the same version on any machine that opens a comp referencing the gizmo.
4. For the examples use **File → Open Comp** and choose an `.nk` in `examples`. Keep `examples/assets` beside the aura comp so its relative Read path resolves. In Indie, save your working copy as `.nkind`.

Foundry documents support for loading standard scripts and gizmos in Indie and explains the encrypted clipboard and save formats. [Nuke Indie FAQ](https://www.foundry.com/products/nuke-family/nuke-indie/faq)

## Use the node

Connect the graded plate to **Image**. By default the plate also drives the glow. Connect a coverage-weighted emission pass to **Emitter** to choose a different light source. **Composite** takes its alpha and auxiliary channels from Image. The isolated light outputs carry RGB with zero alpha. Use an RGB Plus merge to accumulate those passes.

| Control | What to look for |
| --- | --- |
| Output | **Qualified source** shows what passes the key. **Core only**, **Inner bloom only**, and **Outer halo only** isolate each band. **Glow only** shows the sum. |
| Composite mode | **Add** adds scene-linear light and allows highlights to keep rising. **Screen** uses Nuke's native RGB Screen merge. The selector affects the Composite output. |
| Key from, Threshold, Soft knee | **Max RGB** is useful for saturated blue and magenta. The two luminance options use ACEScg or Rec.709 primaries. Use Threshold 0 to pass a clean emitter. Raise it to select brighter pixels, then feather the transition with Soft knee. |
| Core, Inner bloom and Halo size / gain | Size controls spread in input pixels. Gain sets each band's contribution. Mute a band with gain 0. |
| Master width, Horizontal stretch | Scale all three bands together or stretch them horizontally. At double resolution, double Master width to keep the same relative coverage. |
| RGB halo widths, Outer color mix | Adjust each channel's outer spread. Outer color mix 0 keeps the emitter hues. Increasing it tints the halo and, more lightly, the inner bloom. |
| Glow exposure, Glow mix | One stop doubles the glow contribution. Mix scales the light after extraction and filtering. It also scales single-band outputs, so it works as a pass fader. |

## Try the examples

### Three passes on the aura

Open [aura_three_pass.nk](examples/aura_three_pass.nk). It includes the original full-resolution 1920 × 1080 RGBA pixels from one scene-linear Karma EXR, stored as half-float with the auxiliary render layers removed. The grade is a native RGB ColorCorrect with master saturation **2.57**. Both the grade and the glow are editable.

| Pass | Output | Threshold | Size | Gain | Glow mix |
| --- | --- | ---: | ---: | ---: | ---: |
| Core | Core only | 0.15 | 3 px | 0.65 | 0.70 |
| Inner bloom | Inner bloom only | 0.35 | 22 px | 0.85 | 0.55 |
| Outer bloom | Outer halo only | 0.50 | 100 px | 1.25 | 0.26 |

All three instances read the same graded image. Their light is added together, then added to that image once. The outer pass uses red, green and blue widths of **1 / 1.2 / 1.4**, with Outer color mix at **0**. For a subtler blue fringe below the arc, lower **OuterBloom → Glow mix** first. To recover separation between the white filaments, lower **InnerBloom → Glow mix**.

Viewer inputs **1–5** are final, graded source, core, inner and outer. To compare final Add and Screen, change the operation on **FinalComposite**. Leave the two upstream pass merges on Plus. To compare with Sapphire, branch its Source from **ColorCorrect2**, match the Viewer transform and wipe between the two finals.

### Isolating an emitter

Open [emitter_strip.nk](examples/emitter_strip.nk). A procedural two-color strip supplies an emission pass over a gray plate. The separate Emitter connection keeps the gray field out of the glow calculation. Viewer **1** shows the composite, **2** shows the plate and **3** shows the emission. Switch the gizmo between **Add** and **Screen** or disconnect Emitter to see what changes.

## How the falloff works

The key applies one soft-knee weight to all three RGB channels. Each band combines two full-resolution Gaussian blurs at **0.64×** and **1.48×** its nominal size with weights of **0.58** and **0.42**. Closely spaced filaments build up in the inner band. The broad, lower-intensity outer band can reach into black while the core stays sharp. This is an original multi-scale approximation. Sapphire's published controls informed the comparison. [Sapphire S_Glow](https://borisfx.com/documentation/sapphire/ofx/glow/) · [Multi-scale bloom](https://dev.epicgames.com/documentation/en-us/unreal-engine/bloom-in-unreal-engine) · [Nuke Merge operations](https://learn.foundry.com/nuke/content/reference_guide/merge_nodes/merge.html)

The example uses an ACEScg working space with Nuke 17's bundled CG ACES 1.3 configuration. For the illustrated comparison, choose the **ACES 1.0 – SDR Video** view on an sRGB display. The alpha was checked for graph connections, control routing, pass math and the sample EXR round-trip. Native rendering and a pixel-level Sapphire match remain unverified.
