# CAD

`R53_W11_engine_and_G285_gearbox.zip` is the original STEP export of the engine and gearbox. It opens in Fusion, FreeCAD, SolidWorks and most other CAD programs.

## The scripts

The scripts that first generated these parts were lost. The ones in `scripts/parts` were rebuilt by measuring the export, and each one is checked against it.

- **104 of the 148 different parts have a script.** They match the originals to within 0.2% of volume and 0.06 mm at the sampled points.
- **44 parts have no script yet.** They are exact in the export, and `original.py` saves any of them as its own STEP file.
- **The engine bay is not covered.** The radiator, hoses, wiring and so on exist only as meshes in `site/`.

The rebuilt scripts hold measured coordinates, not named dimensions like "bore" or "stroke". You can change the numbers, but related parts will not follow along.

Parts without a script: `block`, `ladder`, `pan`, `pickup`, `oil_jets`, `dip_handle`, `filter`, `head`, `cover`, `sc_case`, `sc_gearcase`, `pump_case`, `inlet`, `tb_body`, `air_hose`, `sc_outlet`, `horn_l`, `horn_r`, `manifold`, `injectors`, `bypass`, `ex_man`, `leads`, `sc_pulley`, `ac_pulley`, `crank`, `piston0`, `ri0_n1`, `re0`, `skirt_1`, `plug_1`, `dmf_primary`, `dmf_secondary`, `diaphragm`, `clutch_cover`, `input_shaft`, `gearbox_case`, `shift_tower`, `bell_housing`, `wheel_1`, `wheel_2`, `wheel_3`, `wheel_reverse`, `diff_ring_gear`.

## Setup

    python -m venv venv
    venv/bin/pip install "build123d==0.15.0" scipy
    cd scripts

On Windows, use `venv\Scripts\pip` instead. Run the commands below with that environment's Python.

    python check.py oil_cap       compare a script with the original
    python original.py head       save one original part as head.step

## Put a changed part into the app

1. Change a script in `parts/` and save its result with build123d's `export_step`, or edit the part in a CAD program and save it as STEP. Units are millimetres.
2. Convert it, once for computers and once for phones:

       python to_app.py my_part.step oil_cap ../../site/meshes.json
       python to_app.py my_part.step oil_cap ../../site/mesh-lite.json 0.4

3. Run the site locally (see the main README) and look at it.

**Position matters.** Parts that stay still, such as the block, covers and brackets, keep their place in the engine, so export them where they are. Parts that move or repeat, such as pistons, valves, gears and pulleys, are stored around their own centre and placed by `app.js`. Match the position of the mesh you are replacing; `decode` in `to_app.py` reads it back.

Some names differ between the CAD and the app: `gearbox_case` is `gcase`, `bell_housing` is `bell`, `ring_gear` is `fly_gear`, `dmf_primary` is `fly_pri` and `dmf_secondary` is `fly_sec`.

**A completely new part** also needs an entry in `app.js` (see the `FIX` table) and a description in `parts-info.js`.
