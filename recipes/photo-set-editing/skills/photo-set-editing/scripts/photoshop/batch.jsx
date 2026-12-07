// Render JOBS (from make_jobs.py) through Camera Raw into OUTDIR.
// Include after xmpset.jsx and the jobs file; see run_example.jsx.
// Optional globals before including: PREVIEW_ONLY = true (1600 px previews only, into "OUTDIR (preview)"),
// LUMA_CURVE_PTS = [[in,out],...] (luminance-only S-curve; default is gentle).
//
// Safety by structure:
// - documents the person already has open are never touched; only documents this script opens are closed;
// - an output folder that already holds files is refused, so no earlier version is overwritten;
// - a job whose file lies inside SOURCE_DIR (the originals, written by make_jobs.py) is refused.
app.displayDialogs = DialogModes.NO;
app.preferences.rulerUnits = Units.PIXELS;

var AUX = "http://ns.adobe.com/exif/1.0/aux/", EXIF = "http://ns.adobe.com/exif/1.0/", EXEX = "http://cipa.jp/exif/1.0/";
var LUMA_CURVE = (typeof LUMA_CURVE_PTS != "undefined") ? LUMA_CURVE_PTS : [[0, 0], [50, 44], [128, 130], [200, 208], [255, 255]];
var PREVIEW = (typeof PREVIEW_ONLY != "undefined" && PREVIEW_ONLY);
var OUT = PREVIEW ? OUTDIR + " (preview)" : OUTDIR;

function norm(p) { return String(p).replace(/\\/g, "/").replace(/\/+$/, "").toLowerCase(); }
function insideSource(path) {
  if (typeof SOURCE_DIR == "undefined" || !SOURCE_DIR) return false;
  var s = norm(SOURCE_DIR), p = norm(path);
  return p == s || p.indexOf(s + "/") == 0;
}
function drop(x, ns, names) { for (var i = 0; i < names.length; i++) x.deleteProperty(ns, names[i]); }
function cleanMeta(doc) {  // XMP side; binary EXIF still needs strip_identifying_exif.py afterwards
  var x = new XMPMeta(doc.xmpMetadata.rawData);
  XMPUtils.removeProperties(x, CRS, "", XMPConst.REMOVE_ALL_PROPERTIES);
  drop(x, AUX, ["SerialNumber", "LensSerialNumber", "ImageNumber", "OwnerName"]);
  drop(x, EXEX, ["BodySerialNumber", "LensSerialNumber", "CameraOwnerName"]);
  drop(x, EXIF, ["GPSLatitude", "GPSLongitude", "GPSAltitude", "GPSAltitudeRef", "GPSTimeStamp", "GPSVersionID"]);
  x.deleteProperty(XMPConst.NS_XMP_MM, "History");
  doc.xmpMetadata.rawData = x.serialize();
}
function lumaCurve(doc) {  // needs RGB: Camera Raw may hand over Lab, so convert first
  var top = doc.activeLayer.duplicate();
  top.adjustCurves(LUMA_CURVE);
  top.blendMode = BlendMode.LUMINOSITY;
  doc.flatten();
}
function saveJpg(doc, path, q) {
  var o = new JPEGSaveOptions(); o.quality = q; o.embedColorProfile = true; o.formatOptions = FormatOptions.OPTIMIZEDBASELINE;
  doc.saveAs(new File(path), o, true);
}

var log = [];
var outFolder = Folder(OUT);
var allowExisting = (typeof ALLOW_EXISTING_OUTDIR != "undefined" && ALLOW_EXISTING_OUTDIR);
if (outFolder.exists && outFolder.getFiles().length > 0 && !allowExisting) {
  log.push("REFUSED: output folder already has files: " + OUT + "  (choose a new folder for this version)");
} else {
  if (!outFolder.exists) outFolder.create();
  if (!PREVIEW && !Folder(OUT + "/Full resolution").exists) Folder(OUT + "/Full resolution").create();
  for (var k = 0; k < JOBS.length; k++) {
    var J = JOBS[k], doc = null;
    try {
      if (insideSource(J.raw)) throw new Error("refusing to touch a file inside SOURCE_DIR: " + J.raw);
      var t0 = new Date().getTime();
      setCrs(J.raw, J.props);
      doc = app.open(new File(J.raw));
      doc.convertProfile("sRGB IEC61966-2.1", Intent.RELATIVECOLORIMETRIC, true, false);
      lumaCurve(doc);
      doc.bitsPerChannel = BitsPerChannelType.EIGHT;
      cleanMeta(doc);
      if (!PREVIEW) saveJpg(doc, OUT + "/Full resolution/" + J.name + ".jpg", 11);
      var w = doc.width.as("px"), h = doc.height.as("px"), s = (PREVIEW ? 1600 : 2560) / Math.max(w, h);
      if (s < 1) doc.resizeImage(UnitValue(Math.round(w * s), "px"), UnitValue(Math.round(h * s), "px"), 300, ResampleMethod.BICUBICAUTOMATIC);
      saveJpg(doc, OUT + "/" + J.name + ".jpg", 10);
      log.push(J.name + " ok " + w + "x" + h + " " + (new Date().getTime() - t0) + "ms");
    } catch (e) {
      log.push(J.name + " ERR line " + e.line + ": " + e);
    } finally {
      if (doc) { try { doc.close(SaveOptions.DONOTSAVECHANGES); } catch (e2) {} }  // only the document this job opened
    }
  }
}
log.join("\n");
