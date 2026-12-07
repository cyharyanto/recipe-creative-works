# Scripts for the worked example

Helpers used in the worked example. They are examples of mechanisms, not requirements: use them, adapt them, or replace them with your own tools. **Test each on 2 to 4 copies before a batch.**

| Script | Outcome it serves | Notes |
|---|---|---|
| `fingerprint.py` | O1 originals untouched, provably | `create` before work, `verify` at the end; manifest kept outside the source folder |
| `inventory.py` | Inventory from metadata, not file names | Writes a starter `project.json` (refuses to overwrite) |
| `make_jobs.py` | Repeatable per-photo settings | Look < device < photo settings < crop; crops given on the upright image and mapped to sensor space |
| `photoshop/xmpset.jsx`, `photoshop/batch.jsx`, `photoshop/run_example.jsx` | Rendering through Photoshop + Camera Raw | Writes settings into the **copies**, renders full resolution and 2560 px JPEGs, applies a luminance-only curve |
| `measure_whites.py` | O2 consistency, measured | Whites in CIELAB per frame and the set's spread |
| `scene_strips.py` | O2 consistency, judged by eye | Frames of one moment side by side |
| `review_sheet.py` | O3 story: sharpness and level | Grid overlay and a 1:1 crop of the sharpest region; a flag, not a verdict |
| `strip_identifying_exif.py` | O5 private and shareable | Lossless EXIF edit, pixels verified identical |
| `preview_extract.py` | Fast culling without developing RAW files | Camera's embedded preview, upright |
| `contact_sheets.py` | O3 near-duplicates removed | Shooting order, seconds between frames, perceptual difference |
| `variant_jobs.py` | Test kitchen: compare settings on one photo | For example a white-balance grid, or perspective correction off/auto/vertical |
| `fit_wb.py` | O2 matching devices, measured | Fits how Temperature and Tint move colour, solves for the match |
| `compare_regions.py` | O2 matching devices, verified | Colour difference (dE) on the same objects in two images |
| `face_crops.py` | O3 subject sharp at viewing size | 1:1 crops from the sharing-size files |
| `common.py` | Shared by the other scripts | File types, id matching, fonts, colour and regions: keep the scripts folder together |

## Requirements

- Python 3.10+ with the packages in `requirements.txt` (install in a virtual environment: `pip install -r requirements.txt`). Keep the folder together: some scripts share helpers.
- For the Photoshop path: Adobe Photoshop with Camera Raw, scriptable from your shell (tested: Windows 11, Photoshop 2027, Camera Raw 19, via COM from WSL). Other versions and macOS are untested.

## A typical sequence

Run it from a working folder outside this repository, so private by-products (manifests, jobs, review sheets) never land here.

```bash
python fingerprint.py create "<originals>" manifest.sha256
# copy originals to a labelled working folder; point everything below at the copies
python inventory.py "<copies>" project.json --source-dir "<originals as the editor sees them>" --work-dir "<copies as the editor sees them>" --output-dir "<new output folder>"
python preview_extract.py "<copies>" previews && python contact_sheets.py previews sheets --project project.json   # cull
# edit project.json: drop rejects, set aspects, crops, device settings (start from assets/project.example.json)
python make_jobs.py project.json photoshop/jobs.jsx --only <2-4 test files>   # test kitchen first
# run photoshop/run_example.jsx, inspect, adjust, then make jobs for all
# (batch.jsx refuses an output folder that already has files: use a new folder per version;
#  previews go to "<output folder> (preview)"; documents you already have open are left alone)
# matching two devices: render a white-balance grid on one shared scene, then fit and verify
python variant_jobs.py project.json photoshop/jobs.jsx --photo <file> --vary Temperature=2950,3150 --vary Tint=-5,10 --output-dir "<new probe folder>"
python fit_wb.py "<reference render>" regions.json "<probe folder>"/*.jpg --use <white regions>
python compare_regions.py "<reference render>" "<other device render>" regions.json
python measure_whites.py "<output folder>"
python scene_strips.py "<output folder>" strips scenes.json
python review_sheet.py "<output folder>" review
python face_crops.py "<output folder>" points.json faces   # judge faces at sharing size
python strip_identifying_exif.py "<output folder>"/*.jpg "<output folder>/Full resolution"/*.jpg
python fingerprint.py verify "<originals>" manifest.sha256
```
