# Notes: driving Photoshop and Camera Raw by script

Observed on Windows 11, Photoshop 2027 (28.x) and Camera Raw 19.0, driven from WSL. Other versions and platforms may differ: **test each note in your own kitchen before relying on it.**

## Driving Photoshop

- From WSL, Photoshop's COM interface is reachable through Windows PowerShell:
  `powershell.exe -NoProfile -Command "$ps = New-Object -ComObject Photoshop.Application; $ps.DoJavaScriptFile('E:\path\script.jsx')"`
  The script's last expression is returned as text, which is a convenient log channel.
- Set `app.displayDialogs = DialogModes.NO` so RAW files open with their stored settings and no dialog.
- Close only the documents your script opened (`SaveOptions.DONOTSAVECHANGES`), never documents the person already had open: they may hold unsaved work.
- Transient WSL interop errors (for example `UtilAcceptVsock ... accept4 failed`) happened twice; a health check (a trivial `cmd.exe /c echo`) and one retry resolved them.

## What Camera Raw hands over

- Opened RAW documents arrived as **16-bit Lab** in this setup; `doc.colorProfileName` throws in that state.
- JPEG save needs 8 bits: convert to sRGB first (`doc.convertProfile("sRGB IEC61966-2.1", ...)`), then set 8 bits.
- DOM `adjustCurves` fails in Lab; it works after converting to RGB. A luminance-only curve: duplicate the layer, `adjustCurves(points)`, set `blendMode = BlendMode.LUMINOSITY`, flatten.

## Where settings live

- Proprietary RAW: a sidecar `.xmp` next to the file. DNG: settings embedded in the DNG itself, so edit **copies** only.
- Settings can be written with ExtendScript's XMP library (`AdobeXMPScript`): `XMPFile(..., OPEN_FOR_UPDATE)` for DNG, `XMPMeta` text for sidecars. Namespace `http://ns.adobe.com/camera-raw-settings/1.0/`.
- Useful keys: `Temperature`, `Tint`, `WhiteBalance` (`Custom`), `Exposure2012`, `Contrast2012`, `Highlights2012`, `Shadows2012`, `Whites2012`, `Blacks2012`, `Texture`, `Clarity2012`, `Dehaze`, `Vibrance`, `Saturation`, HSL keys such as `HueAdjustmentOrange`, colour grading via `SplitToning*` and `ColorGrade*`, `PostCropVignette*`, `LensProfileEnable`, `AutoLateralCA`, `PerspectiveUpright` (1 was Auto in this run), crop keys below.

## AI Denoise (Camera Raw 19)

- A checkbox and Amount in the Detail panel; stored as a `crs:FilterList` entry named `Enhance` with per-image digests, plus a binary `.acr` cache beside sidecar files.
- **Do not copy the filter block between images**: in this run it blended the source image into the target (ghosting).
- Practical split: the person applies Denoise once to all selected copies in the Camera Raw interface (select all, tick, Done); scripts then change other settings, which kept Denoise valid in tests.
- Clicking Done also records each image's as-shot white balance in its settings, which a script can then read.

## Crops

- `HasCrop`, `CropLeft`, `CropTop`, `CropRight`, `CropBottom` (fractions), `CropAngle`, `CropConstrainToWarp`.
- Coordinates are in **unrotated sensor space**. For a crop described on the upright image (u across, v down, 0 to 1):
  - orientation 1: `L, T, R, B = uL, vT, uR, vB`
  - orientation 8 (90° CCW to display): `L, R, T, B = 1 - vB, 1 - vT, uL, uR`
  - orientation 6 (90° CW to display): `L, R, T, B = vT, vB, 1 - uR, 1 - uL`
- With perspective correction on, set `CropConstrainToWarp = 1` so the crop stays inside the corrected image; output kept exact 3:2 and 4:5 ratios in this run.

## White balance behaviour

- Per-frame automatic white balance drifted widely under constant lighting; one fixed value per camera worked better.
- Slider response differs by camera: measure it (render a 2×2 grid of Temperature and Tint on one frame, fit Lab a*/b* of reference regions, solve for the match) instead of assuming Tint is green-magenta.

## Metadata

- Photoshop rewrites binary EXIF from its own copy of the camera data, so removing serial numbers from XMP alone is not enough. Removing the EXIF tags afterwards with a lossless EXIF writer (for example `piexif.insert`) worked, and the decoded pixels were identical before and after.
