<?xml version='1.0'?>
<workbook>
  <preferences>

    <!-- POLYGONS: median price per person. No basemap, so this carries the geography. -->
    <color-palette name="SF Price Sequential" type="ordered-sequential">
      <color>#eef5fe</color>
      <color>#cce3fd</color>
      <color>#9dc8f7</color>
      <color>#6aabf1</color>
      <color>#338ced</color>
      <color>#2370cd</color>
      <color>#1b64be</color>
    </color-palette>

    <!-- POINTS, RECOMMENDED: highlight only. Orange = good value, grey = everything else.
         Validated vs darkest polygon: protan dE 26.9, tritan 33.8, contrast >= 3:1. -->
    <color-palette name="SF Value Highlight" type="regular">
      <color>#ea6a10</color>
      <color>#b8b8b8</color>
    </color-palette>

    <!-- POINTS, TWO ORDERED CLASSES. Validated all-pairs: worst dE 25.8. -->
    <color-palette name="SF Value 2-Class" type="ordered-sequential">
      <color>#f89b60</color>
      <color>#9c3d0c</color>
    </color-palette>

    <!-- NOTE: a 3-class orange set was tested and rejected.
         #f89b60 vs #ea6a10 scored dE 11.3 normal-vision, below the 15 floor.
         Ordered ramps rely on position; scattered map points have none. -->

  </preferences>
</workbook>
