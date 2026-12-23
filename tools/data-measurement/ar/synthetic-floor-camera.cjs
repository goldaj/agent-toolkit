/* A reproducible pinhole camera moving above a textured, stationary floor. */
"use strict";
function syntheticFloorCamera({
  width = 120, height = 160, cameraHeight = 1.25, tiltDegrees = 60,
  fov = 70, textureSpacing = .075, blankValue = 110
} = {}) {
  if (![width,height].every(n=>Number.isSafeInteger(n)&&n>0&&n<=2048)
      || !Number.isFinite(cameraHeight)||cameraHeight<=0
      || !Number.isFinite(tiltDegrees)||tiltDegrees<0||tiltDegrees>=90
      || !Number.isFinite(fov)||fov<=0||fov>=180
      || !Number.isFinite(textureSpacing)||textureSpacing<=0
      || !Number.isInteger(blankValue)||blankValue<0||blankValue>255)
    throw new RangeError("Invalid synthetic camera parameters");
  const tilt = tiltDegrees * Math.PI / 180;
  const tangent = Math.tan(fov / 2 * Math.PI / 180), radius = cameraHeight * Math.tan(tilt);
  function corner(x, z) {
    let bits = Math.imul(x, 374761393) + Math.imul(z, 668265263);
    bits = Math.imul(bits ^ (bits >>> 13), 1274126177);
    return (bits ^ (bits >>> 16)) >>> 24;
  }
  function groundValue(x, z) {
    x /= textureSpacing;
    z /= textureSpacing;
    const i = Math.floor(x), j = Math.floor(z), u = x - i, v = z - j;
    return (1 - u) * ((1 - v) * corner(i, j) + v * corner(i, j + 1))
      + u * ((1 - v) * corner(i + 1, j) + v * corner(i + 1, j + 1));
  }
  function frame(degrees, blank = false, range = radius, pitchDegrees = tiltDegrees) {
    // All trajectories use the same point on the floor, including when
    // changing the camera range and pitching up to keep the figure visible.
    if (![degrees,range,pitchDegrees].every(Number.isFinite)||range<0||pitchDegrees<0||pitchDegrees>=90) throw new RangeError("Invalid camera pose");
    const pitch = pitchDegrees * Math.PI / 180;
    const cosTilt = Math.cos(pitch), sinTilt = Math.sin(pitch);
    const angle = degrees * Math.PI / 180, sin = Math.sin(angle), cos = Math.cos(angle);
    const x = range * sin, z = range * cos - radius, grey = new Uint8Array(width * height);
    for (let row = 0; row < height; row++) {
      const up = (1 - 2 * (row + .5) / height) * tangent;
      const along = sinTilt + up * cosTilt;
      const rayDistance = cameraHeight / (cosTilt - up * sinTilt);
      for (let col = 0; col < width; col++) {
        const right = (2 * (col + .5) - width) / height * tangent;
        const gx = x + rayDistance * (right * cos - along * sin);
        const gz = z + rayDistance * (-right * sin - along * cos);
        grey[row * width + col] = blank || rayDistance < 0 ? blankValue : groundValue(gx, gz);
      }
    }
    return {grey, x, z};
  }
  return {frame, width, height, radius, cameraHeight};
}
if (typeof module !== "undefined") module.exports = syntheticFloorCamera;
