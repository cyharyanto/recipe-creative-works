# Worked example: event photos from RAW to a shareable set

A real run, described in generic terms. Tools and brands are the ones used in this run; they are examples, not requirements. Numbers are from the run and show the scale of each effect.

## The brief

- **Set:** 76 RAW files from an evening service in a church: about 60 from an APS-C DSLR (in-camera DNG, ISO 250 to 4000) and about 15 from a Micro Four Thirds camera (proprietary RAW, wide-angle zoom).
- **Intake answers:** shareable JPEGs; warm with subtly dramatic light; mostly candid, portraits fine; standard aspect ratios; **the church is high-key** (white plaster, pale timber), so not dark and moody like a cathedral; originals must stay untouched.
- **Equipment found:** Windows with Adobe Photoshop 2027 and Camera Raw 19 (scriptable through COM from WSL); no Lightroom automation; a recent GPU; Python available for measurement.

## Stages, checkpoints and what each taught

### 1. Plan, then read the manual

- Plan shown to the person first; work started only after approval.
- The person wanted Camera Raw's AI Denoise. The vendor's help pages refused the default fetcher, so they were read with a headless browser. The search summary had claimed a "known issue" for this camera brand's DNGs that **the actual release notes did not contain**; the claim was corrected openly. The supported-formats list confirmed both cameras' files were eligible.

### 2. Safety baseline

- SHA-256 manifest of all 76 originals; copies made to `_work (RAW copies - safe to delete)`; every script pointed at the copies.

### 3. Test kitchen (two files: one per camera, including the ISO 4000 frame)

- Scripted open-and-export worked (about 3 to 4 s per file), but the first save failed: the document was 16-bit. Converting to 8-bit sRGB fixed it.
- Photoshop reported the opened document had **no colour profile**. Later it turned out Camera Raw was handing over **16-bit Lab**; scripted Curves fail in Lab. Fix: convert to sRGB (16-bit) first, then apply curves.
- Denoise could not be set from a script with confidence, so the person ticked Denoise once on the two test copies in Camera Raw. Reading the saved settings showed Denoise is stored as an "Enhance" filter with **per-image** digests and a binary cache.
- **Copying that filter block to another photo produced a ghost of the first photo** in the second. So Denoise has to be computed per image by the application; settings written by script *after* Denoise (white balance, exposure, crop) were tested and kept Denoise valid.
- Crop coordinates turned out to be in **unrotated sensor space**: a top-left crop on a rotated frame appeared bottom-left. Mapping for orientation 8: `x = 1 - v, y = u`; orientation 6: `x = v, y = 1 - u`.

### 4. Cull

- Contact sheets of all frames with time and a similarity hint; bursts grouped; faces checked at pixel level on borderline frames. 45 kept of 76, rejects moved (not deleted) to `_not selected`.
- The person ran Denoise once on all keepers (select all, tick, done); everything else was scripted.

### 5. First grade, and what was wrong with it

- First look: warmth as "as-shot + 400 K" per frame, contrast and darkening for drama. Delivered, and the person said consistency was poor.
- Measurement of the whites (bright, low-chroma pixels) across the set showed why: whites ranged from b* -8 to +32 and L* 61 to 93. The camera's automatic white balance had drifted 2900 to 4950 K **under the same lights**, and an RGB contrast curve pushed saturation in brick and timber frames.
- The person added: the church is high-key; and gave an example trio of the same moment that looked like three different edits. **Same average, different local contrast**: needs eyes, not just numbers.

### 6. Consistency, done properly

- **One white balance per camera**, from the median of what all its frames implied (about 3300 K for the DSLR; about 3100 K for the second camera).
- **Contrast on luminance only:** curves applied on a duplicate layer in Luminosity blend mode.
- **High key:** whites anchored around L* 88 to 93 without clipping.
- **Cross-camera match** on the same family photographed by both cameras 21 seconds apart. A 2×2 probe of Temperature and Tint, fitted per region, showed the second camera's Tint moved **mostly yellow-blue**, not green-magenta as assumed; the guess had made things worse. After fitting: whites and skin within dE about 2.4 to 3.6; a small hue shift on orange and red and a blue correction finished it.
- Result: whites spread fell from sd 7.0 to 2.3 (L*), 2.1 to 0.7 (a*), 7.5 to 4.1 (b*, the rest being frames genuinely lit by warm brick).
- Then by eye, scene by scene, in side-by-side strips: local contrast added only to flat altar-wide frames; nave frames lifted.

### 7. Story pass (after the person asked for it)

- Sharpest-region maps flagged frames where focus landed on fabric or stone; faces were then judged **at sharing size**. Five outputs dropped (a motion-blurred subject, a soft face, and all three extra close-up crops).
- Wide-angle group shots and aisle frames leaned; Camera Raw **Upright Auto** was compared with Off and Vertical on three frames and chosen; crops constrained to the corrected image.
- About 30 frames re-cropped to put the gesture or expression forward; three crop mistakes caught on review (a blurred foreground head, a cut-off head, a subject pushed to the edge after the perspective correction) and fixed.

### 8. Plate and clean up

- Each version exported to a new folder (v1, v2, v3) so the person could compare; full resolution and 2560 px for sharing; sRGB.
- Serial numbers and GPS removed losslessly (pixels verified identical); date and camera model kept.
- All 76 originals verified against the manifest at the end. Working folders listed as safe to delete; nothing deleted.

## What to reuse

- The order: intake → plan → manual → test kitchen → samples → batch → measure → eye → story → export → verify.
- Fixed per-device white balance from the set's median; whites as the anchor; luminance-only contrast; probe a device's response before matching.
- Judge sharpness and crops at the viewing size; keep group photos complete.
- New folder per version; rejects set aside; originals fingerprinted.

See [camera-raw-scripting-notes.md](camera-raw-scripting-notes.md) for the tool-specific details behind these steps.
