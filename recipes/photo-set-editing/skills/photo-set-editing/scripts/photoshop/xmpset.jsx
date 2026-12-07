// Write Camera Raw (crs:) settings into a RAW *copy*: the .xmp sidecar for proprietary RAW,
// the embedded XMP for DNG. Never point this at original files.
// setCrs(path, {Key: value, ...}); a value of null deletes the key.
if (!ExternalObject.AdobeXMPScript) ExternalObject.AdobeXMPScript = new ExternalObject('lib:AdobeXMPScript');
var CRS = "http://ns.adobe.com/camera-raw-settings/1.0/";
function applyCrs(x, props) {
  for (var k in props) {
    if (props[k] === null) x.deleteProperty(CRS, k);
    else x.setProperty(CRS, k, String(props[k]));
  }
}
function setCrs(rawPath, props) {
  if (/\.dng$/i.test(rawPath)) {
    var xf = new XMPFile(rawPath, XMPConst.FILE_UNKNOWN, XMPConst.OPEN_FOR_UPDATE);
    var x = xf.getXMP();
    applyCrs(x, props);
    if (!xf.canPutXMP(x)) { xf.closeFile(); throw new Error("cannot put XMP " + rawPath); }
    xf.putXMP(x);
    xf.closeFile(XMPConst.CLOSE_UPDATE_SAFELY);
  } else {
    var f = new File(rawPath.replace(/\.\w+$/, ".xmp"));
    var x;
    if (f.exists) { f.encoding = "UTF8"; f.open("r"); x = new XMPMeta(f.read()); f.close(); }
    else x = new XMPMeta();
    applyCrs(x, props);
    f.encoding = "UTF8"; f.open("w"); f.write(x.serialize(XMPConst.SERIALIZE_OMIT_PACKET_WRAPPER)); f.close();
  }
}
