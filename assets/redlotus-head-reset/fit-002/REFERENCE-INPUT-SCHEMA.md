# Local annotation input schema
Supply an independent authorized front and side reference. Do not commit your
private input. Coordinates are in the original drawing's pixel space (origin
top left); the exact private drawings and target coordinates used by this study
are intentionally not included. The numerical solver reads:
```json
{
  "front_panel": {
    "points": [{"name": "image_left_pupil_center", "xy": ["X", "Y"], "confidence": 0.9}],
    "silhouette_low_confidence": [{"side": "image_left", "xy": ["X", "Y"], "confidence": 0.5}]
  },
  "side_panel": {
    "points": [{"name": "eye_visible_center", "xy": ["X", "Y"], "confidence": 0.5}]
  }
}
```
Replace X/Y strings with numeric coordinates. See source-A-public-landmarks.json
for correspondence names. Supply both pupil centers in the front panel, eye
center and chin_bottom in each view. Include the full supported front and side
point sets to evaluate those regions. Each side's jaw contours should be
ordered upper to lower. Confidence belongs to the annotation, not the model.
The solver can optionally consume a human-rechecked_xy correction of the side
eye center. These are actual author annotations of the source-only mesh;
target annotations belong to the user and are not bundled. Input scale, pitch
and yaw are approximate independently fitted cameras and not a measurement of
physical depth. Do not fit occluded, inconsistent points as exact measurements.
