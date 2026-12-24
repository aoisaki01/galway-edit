// Pure ES3 ExtendScript Headless Motion-Craft Builder for Adobe After Effects 2024
// Project: "Leverage Terbesar Di Bisnis: Pricing Power" - Gemini Hydrogen Director Version
// Source: Ferry Irwandi x Timothy Ronald - Devil's Advocate (24:57.45 - 25:45.825, 48.375s, 16:9, 24fps)
// Built strictly per updated galway-edit Scene Director Playbook + AE Headless Workflow:
// - Headless-safe warm tungsten color grade (ZERO ADBE Lumetri)
// - Pure ASCII ES3, reuses app.project directly (ZERO app.project.close/app.newProject at startup)
// - Side-by-Side Glowing Stacked Typography (Timothy left, warm obsidian feathered column right) for Beats 1 & 3
// - Anti-Boredom Pacing: 6 dynamic beats (<= 5.5s each), ZERO cloned templates from v1:
//   * Beat 1 (0.00-5.40s): Side-by-Side Hook ("TANPA / 1 JUTA / CUSTOMER" + crimson strike)
//   * Beat 2A (5.40-10.90s): Archival Broadsheet 2-Column Density Comparison ("VOLUME MASSAL 1M+ vs BLOOMBERG NET PROFIT")
//   * Beat 2B (10.90-15.80s): Real Wikipedia Bloomberg_Terminal 3D Optical Web + DOM Stabilo ("85% revenue / $30,000/yr")
//   * Beat 2C (15.80-19.65s): Return to Timothy Close-Up Double Punch ("KARENA HARGANYA MAHAL.")
//   * Beat 3 (19.65-31.90s): Uncluttered Ferry Irwandi Reaction + Side-by-Side 3-Lever Stack ("01 OPS / 02 VOLUME / 03 PRICING")
//   * Beat 4A (31.90-35.50s): Real Investments Blog 3D Optical Essay ("Buffett & Munger: raise prices 10% a year")
//   * Beat 4B (35.50-38.95s): Authentic Wide 2-Shot Chalkboard Cutaway (100% locked to real 35.50s camera cut)
//   * Beat 4C (38.95-45.00s): Real SBO Financial Article -> Snappy Vertical Snap onto 1973-1983 Price Increase Chart!
//   * Beat 5 (45.00-48.375s): Zero-Badge Warm Obsidian Closing Verdict Card ("PRICING POWER.") + discreet ixtaworks watermark

(function () {
  var PROJ_DIR = "c:/Users/Carlos/Documents/antigravity/agitated-raman/projects/yt_gWVKBso3zjM_hydrogen";
  var AE_DIR = PROJ_DIR + "/ae_native";
  var OUT_AEP = AE_DIR + "/Timothy_PricingPower_Hydrogen_AE2024.aep";
  var LOG_FILE = AE_DIR + "/build_log.txt";

  var W = 1920;
  var H = 1080;
  var FPS = 24;
  var DUR = 48.375;

  function log(msg) {
    try {
      var lf = new File(LOG_FILE);
      lf.encoding = "UTF-8";
      lf.open("a");
      lf.writeln(msg);
      lf.close();
    } catch (e) {}
  }

  function hex(h) {
    return [((h >> 16) & 255) / 255, ((h >> 8) & 255) / 255, (h & 255) / 255];
  }

  function makeEase(dim, speed, inf) {
    var arr = [];
    for (var d = 0; d < dim; d++) arr.push(new KeyframeEase(speed, inf));
    return arr;
  }

  function propDim(prop) {
    try {
      var v = prop.value;
      if (v instanceof Array) return v.length;
    } catch (e) {}
    return 1;
  }

  function setExpoOut(prop, t0, v0, t1, v1) {
    prop.setValueAtTime(t0, v0);
    prop.setValueAtTime(t1, v1);
    var dim = propDim(prop);
    var k1 = prop.nearestKeyIndex(t0);
    var k2 = prop.nearestKeyIndex(t1);
    try {
      prop.setTemporalEaseAtKey(k1, makeEase(dim, 0, 12), makeEase(dim, 0, 10));
      prop.setTemporalEaseAtKey(k2, makeEase(dim, 0, 94), makeEase(dim, 0, 14));
    } catch (e) {}
  }

  function setWhipKeys(prop, pairs, outInf, inInf) {
    for (var i = 0; i < pairs.length; i++) {
      prop.setValueAtTime(pairs[i][0], pairs[i][1]);
    }
    var dim = propDim(prop);
    var oI = outInf || 70;
    var iI = inInf || 88;
    for (var k = 1; k <= prop.numKeys; k++) {
      try {
        prop.setTemporalEaseAtKey(k, makeEase(dim, 0, iI), makeEase(dim, 0, oI));
      } catch (e) {}
    }
  }

  function setGlideKeys(prop, pairs) {
    for (var i = 0; i < pairs.length; i++) {
      prop.setValueAtTime(pairs[i][0], pairs[i][1]);
    }
    var dim = propDim(prop);
    for (var k = 1; k <= prop.numKeys; k++) {
      try {
        prop.setTemporalEaseAtKey(k, makeEase(dim, 0, 48), makeEase(dim, 0, 48));
      } catch (e) {}
    }
  }

  function setHoldKeys(prop, pairs) {
    for (var i = 0; i < pairs.length; i++) {
      prop.setValueAtTime(pairs[i][0], pairs[i][1]);
      prop.setInterpolationTypeAtKey(i + 1, KeyframeInterpolationType.HOLD, KeyframeInterpolationType.HOLD);
    }
  }

  function addPosterizeTime(lyr, fpsVal) {
    var f = fpsVal || 12;
    try {
      var pt = lyr.property("Effects").addProperty("ADBE Posterize Time");
      pt.property(1).setValue(f);
    } catch (e) {}
    try {
      if (!lyr.adjustmentLayer) {
        var posP = lyr.property("Transform").property("Position");
        if (posP.numKeys > 0) posP.expression = "posterizeTime(" + f + "); value;";
        var opP = lyr.property("Transform").property("Opacity");
        if (opP.numKeys > 0) opP.expression = "posterizeTime(" + f + "); value;";
        lyr.motionBlur = false;
      }
    } catch (e) {}
  }

  function addTactileEdges(lyr, border, scale) {
    try {
      var re = lyr.property("Effects").addProperty("ADBE Roughen Edges");
      re.property(3).setValue(border || 2.2);
      re.property(6).setValue(scale || 24);
    } catch (e) {}
  }

  function addGaussianBlur(lyr, blurriness, repeatEdge) {
    try {
      var gb = lyr.property("Effects").addProperty("ADBE Gaussian Blur 2");
      gb.property(1).setValue(blurriness);
      if (repeatEdge) gb.property(3).setValue(1);
      return gb;
    } catch (e) {}
    return null;
  }

  function addWarmGrade(lyr) {
    // 100% headless-safe warm tungsten editorial grade (calibrated for moody Devil's Advocate podcast)
    try {
      var bc = lyr.property("Effects").addProperty("ADBE Brightness & Contrast 2");
      bc.property(1).setValue(8);
      bc.property(2).setValue(10);
      var hs = lyr.property("Effects").addProperty("ADBE HUE SATURATION");
      hs.property("Master Saturation").setValue(-6);
      var cb = lyr.property("Effects").addProperty("ADBE Color Balance 2");
      cb.property(1).setValue(4);
      cb.property(2).setValue(1);
      cb.property(3).setValue(-5);
      cb.property(4).setValue(10);
      cb.property(5).setValue(4);
      cb.property(6).setValue(-10);
      cb.property(7).setValue(13);
      cb.property(8).setValue(6);
      cb.property(9).setValue(-12);
      cb.property(10).setValue(1);
      var pf = lyr.property("Effects").addProperty("ADBE Photo Filter");
      pf.property(2).setValue(hex(0xEC8A00));
      pf.property(3).setValue(14);
      pf.property(4).setValue(1);
    } catch (e) {}
  }

  function addGlow(lyr, thresh, radius, intensity) {
    try {
      var fx = lyr.property("Effects").addProperty("ADBE Glo2");
      fx.property(2).setValue(thresh);
      fx.property(3).setValue(radius);
      fx.property(4).setValue(intensity);
    } catch (e) {}
  }

  function addDropShadow(lyr, op, dist, soft, colorHex) {
    try {
      var fx = lyr.property("Effects").addProperty("ADBE Drop Shadow");
      if (colorHex !== undefined) fx.property(1).setValue(hex(colorHex));
      fx.property(2).setValue(op);
      fx.property(3).setValue(135);
      fx.property(4).setValue(dist);
      fx.property(5).setValue(soft);
    } catch (e) {}
  }

  function styleTextDoc(lyr, str, fontName, fontSize, colorHex, justify, tracking) {
    var td = lyr.property("Source Text").value;
    td.resetCharStyle();
    td.text = str;
    td.font = fontName;
    td.fontSize = fontSize;
    td.fillColor = hex(colorHex);
    td.fauxBold = false;
    td.fauxItalic = false;
    td.applyStroke = false;
    td.justification = justify || ParagraphJustification.CENTER_JUSTIFY;
    if (tracking !== undefined) td.tracking = tracking;
    lyr.property("Source Text").setValue(td);
  }

  function addText(comp, name, str, fontName, fontSize, colorHex, x, y, inT, outT, justify, tracking) {
    var lyr = comp.layers.addText(str);
    lyr.name = name;
    lyr.motionBlur = true;
    styleTextDoc(lyr, str, fontName, fontSize, colorHex, justify, tracking);
    var rect = lyr.sourceRectAtTime(inT + 0.05, false);
    if (justify === ParagraphJustification.LEFT_JUSTIFY) {
      lyr.property("Transform").property("Anchor Point").setValue([rect.left, rect.top + rect.height * 0.5]);
    } else if (justify === ParagraphJustification.RIGHT_JUSTIFY) {
      lyr.property("Transform").property("Anchor Point").setValue([rect.left + rect.width, rect.top + rect.height * 0.5]);
    } else {
      lyr.property("Transform").property("Anchor Point").setValue([rect.left + rect.width * 0.5, rect.top + rect.height * 0.5]);
    }
    lyr.property("Transform").property("Position").setValue([x, y]);
    lyr.inPoint = inT;
    lyr.outPoint = outT;
    return lyr;
  }

  function addWordRow(comp, prefix, fullStr, timesAbs, fontName, fontSize, yellowSet, yPos, outT, risePx, glowYellow, posterize12) {
    var meas = comp.layers.addText(fullStr);
    styleTextDoc(meas, fullStr, fontName, fontSize, 0xFFFBF2, ParagraphJustification.LEFT_JUSTIFY);
    var tokens = fullStr.split(" ");

    var spM = comp.layers.addText("A A");
    styleTextDoc(spM, "A A", fontName, fontSize, 0xFFFBF2, ParagraphJustification.LEFT_JUSTIFY);
    var wAA = spM.sourceRectAtTime(0, false).width;
    styleTextDoc(spM, "AA", fontName, fontSize, 0xFFFBF2, ParagraphJustification.LEFT_JUSTIFY);
    var spaceW = Math.max(fontSize * 0.26, wAA - spM.sourceRectAtTime(0, false).width);
    spM.remove();

    var wordWidths = [];
    var sumW = 0;
    for (var i = 0; i < tokens.length; i++) {
      styleTextDoc(meas, tokens[i], fontName, fontSize, 0xFFFBF2, ParagraphJustification.LEFT_JUSTIFY);
      var ww = meas.sourceRectAtTime(0, false).width;
      wordWidths.push(ww);
      sumW += ww + (i < tokens.length - 1 ? spaceW : 0);
    }
    meas.remove();

    var xx = W * 0.5 - sumW * 0.5;
    var slideDur = posterize12 ? 0.21 : 0.14;
    for (var j = 0; j < tokens.length; j++) {
      var tok = tokens[j];
      var tOn = timesAbs[Math.min(j, timesAbs.length - 1)];
      var isY = false;
      var clean = tok.toLowerCase().replace(/[.,!?&=():]/g, "");
      for (var yk = 0; yk < yellowSet.length; yk++) {
        if (yellowSet[yk] === clean) { isY = true; break; }
      }
      var colHex = isY ? 0xFFF22F : 0xFFFBF2;
      var lyr = addText(comp, prefix + "_W" + j + "_" + tok, tok, fontName, fontSize, colHex, xx, yPos, tOn, outT, ParagraphJustification.LEFT_JUSTIFY);
      if (isY && glowYellow) addGlow(lyr, 55, 22, 0.48);
      addDropShadow(lyr, 225, 6, 16);
      setExpoOut(lyr.property("Transform").property("Position"), tOn, [xx, yPos + risePx], tOn + slideDur, [xx, yPos]);
      setExpoOut(lyr.property("Transform").property("Opacity"), tOn, 0, tOn + 0.06, 100);
      if (posterize12) addPosterizeTime(lyr, 12);
      xx += wordWidths[j] + spaceW;
    }
  }

  function addRectShape(comp, name, w, h, fillHex, roundness, x, y, inT, outT, strokeHex, strokeW, anchorLeft, anchorBot) {
    var lyr = comp.layers.addShape();
    lyr.name = name;
    lyr.motionBlur = true;
    var grp = lyr.property("Contents").addProperty("ADBE Vector Group");
    var rc = grp.property("Contents").addProperty("ADBE Vector Shape - Rect");
    rc.property("Size").setValue([w, h]);
    rc.property("Roundness").setValue(roundness || 0);
    if (fillHex !== null && fillHex !== undefined) {
      var fl = grp.property("Contents").addProperty("ADBE Vector Graphic - Fill");
      fl.property("Color").setValue(hex(fillHex));
    }
    if (strokeHex !== null && strokeHex !== undefined && strokeW > 0) {
      var st = grp.property("Contents").addProperty("ADBE Vector Graphic - Stroke");
      st.property("Color").setValue(hex(strokeHex));
      st.property("Stroke Width").setValue(strokeW);
    }
    if (anchorLeft) {
      lyr.property("Transform").property("Anchor Point").setValue([-w * 0.5, 0]);
      lyr.property("Transform").property("Position").setValue([x, y]);
    } else if (anchorBot) {
      lyr.property("Transform").property("Anchor Point").setValue([0, h * 0.5]);
      lyr.property("Transform").property("Position").setValue([x, y]);
    } else {
      lyr.property("Transform").property("Position").setValue([x, y]);
    }
    lyr.inPoint = inT;
    lyr.outPoint = outT;
    return lyr;
  }

  function addStabiloStrip(comp, name, xLeft, yTop, wPx, hPx, t0, t1, outT, colorHex) {
    var padX = 10;
    var padY = 6;
    var rw = wPx + padX * 2;
    var rh = hPx + padY * 2;
    var cy = yTop + hPx * 0.5;
    var st = addRectShape(comp, name, rw, rh, colorHex || 0xFFF22F, 6, xLeft - padX, cy, t0, outT, null, 0, true, false);
    st.blendingMode = BlendingMode.MULTIPLY;
    setExpoOut(st.property("Transform").property("Scale"), t0, [0, 100], t1, [100, 100]);
    addTactileEdges(st, 2.2, 30);
    return st;
  }

  function addPathLine(comp, name, pts, strokeHex, strokeW, inT, outT, trimStartT, trimEndT, closed, fillHex) {
    var lyr = comp.layers.addShape();
    lyr.name = name;
    lyr.motionBlur = true;
    var grp = lyr.property("Contents").addProperty("ADBE Vector Group");
    var shProp = grp.property("Contents").addProperty("ADBE Vector Shape - Group");
    var s = new Shape();
    s.vertices = pts;
    s.closed = !!closed;
    shProp.property("Path").setValue(s);
    if (fillHex !== undefined && fillHex !== null) {
      var fl = grp.property("Contents").addProperty("ADBE Vector Graphic - Fill");
      fl.property("Color").setValue(hex(fillHex));
    }
    if (strokeHex !== undefined && strokeHex !== null && strokeW > 0) {
      var st = grp.property("Contents").addProperty("ADBE Vector Graphic - Stroke");
      st.property("Color").setValue(hex(strokeHex));
      st.property("Stroke Width").setValue(strokeW);
      st.property("Line Cap").setValue(2);
      st.property("Line Join").setValue(2);
    }
    if (trimStartT !== undefined && trimEndT !== undefined) {
      var tr = grp.property("Contents").addProperty("ADBE Vector Filter - Trim");
      setExpoOut(tr.property("End"), trimStartT, 0, trimEndT, 100);
    }
    lyr.property("Transform").property("Position").setValue([0, 0]);
    lyr.property("Transform").property("Anchor Point").setValue([0, 0]);
    lyr.inPoint = inT;
    lyr.outPoint = outT;
    return lyr;
  }

  function addWavyMarker(comp, name, xLeft, yBase, widthPx, colorHex, strokeW, inT, outT, drawStart, drawEnd, posterize12) {
    var pts = [];
    var steps = 26;
    for (var i = 0; i <= steps; i++) {
      var u = i / steps;
      pts.push([xLeft + u * widthPx, yBase - 7 * Math.sin(u * Math.PI) + 2.5 * Math.sin(0.45 * (i * 2))]);
    }
    var l = addPathLine(comp, name, pts, colorHex, strokeW, inT, outT, drawStart, drawEnd, false);
    addTactileEdges(l, 2.2, 24);
    if (posterize12) addPosterizeTime(l, 12);
    return l;
  }

  function addArchivalCorners(comp, prefix, x0, y0, x1, y1, colorHex, armLen, inT, outT) {
    addPathLine(comp, prefix + "_TL", [[x0, y0 + armLen], [x0, y0], [x0 + armLen, y0]], colorHex, 3, inT, outT);
    addPathLine(comp, prefix + "_TR", [[x1 - armLen, y0], [x1, y0], [x1, y0 + armLen]], colorHex, 3, inT, outT);
    addPathLine(comp, prefix + "_BL", [[x0, y1 - armLen], [x0, y1], [x0 + armLen, y1]], colorHex, 3, inT, outT);
    addPathLine(comp, prefix + "_BR", [[x1 - armLen, y1], [x1, y1], [x1, y1 - armLen]], colorHex, 3, inT, outT);
  }

  function addTiltShiftFocusBand(comp, name, inT, outT, bandTopY, bandBotY, blurPx, featherY) {
    var adj = comp.layers.addSolid(hex(0xFFFFFF), name, W, H, 1, outT - inT);
    adj.startTime = inT;
    adj.inPoint = inT;
    adj.outPoint = outT;
    adj.adjustmentLayer = true;
    addGaussianBlur(adj, blurPx, true);
    var m = adj.property("Masks").addProperty("ADBE Mask Atom");
    m.maskMode = MaskMode.ADD;
    m.inverted = true;
    var sh = new Shape();
    sh.vertices = [[-80, bandTopY], [W + 80, bandTopY], [W + 80, bandBotY], [-80, bandBotY]];
    sh.closed = true;
    m.property("Mask Path").setValue(sh);
    m.property("Mask Feather").setValue([0, featherY]);
    return adj;
  }

  function addLightLeak(comp, name, atT) {
    var lyr = comp.layers.addSolid(hex(0xFF9933), name, W, H, 1, 0.44);
    lyr.startTime = atT - 0.16;
    lyr.inPoint = Math.max(0, atT - 0.16);
    lyr.outPoint = Math.min(DUR, atT + 0.24);
    lyr.blendingMode = BlendingMode.ADD;
    try {
      var ramp = lyr.property("Effects").addProperty("ADBE Ramp");
      setWhipKeys(ramp.property(1), [[Math.max(0, atT - 0.16), [2100, 460]], [Math.min(DUR, atT + 0.24), [-200, 560]]]);
      ramp.property(2).setValue(hex(0xFFFFD8));
      setWhipKeys(ramp.property(3), [[Math.max(0, atT - 0.16), [1100, 1200]], [Math.min(DUR, atT + 0.24), [-900, 1100]]]);
      ramp.property(4).setValue(hex(0xF53810));
      ramp.property(5).setValue(2);
    } catch (e) {}
    setWhipKeys(lyr.property("Transform").property("Opacity"), [
      [Math.max(0, atT - 0.16), 0],
      [atT, 62],
      [Math.min(DUR, atT + 0.24), 0]
    ]);
    return lyr;
  }

  // =========================================================================
  // PRECOMP 1: S2A_Density_Broadsheet (5.40 - 10.90s -> 5.50s)
  // Archival Cream 2-Column Broadsheet Density vs Margin Comparison!
  // =========================================================================
  function buildDensityBroadsheetPrecomp(parentFolder, paperItem) {
    var d = 5.50;
    var c = app.project.items.addComp("S2A_Density_Broadsheet", W, H, 1, d, FPS);
    c.parentFolder = parentFolder;
    c.motionBlur = true;

    c.layers.addSolid(hex(0xF3EFE6), "Cream_Base", W, H, 1, d);
    var grid = c.layers.add(paperItem);
    grid.name = "Archival_Paper_Grain";
    grid.inPoint = 0;
    grid.outPoint = d;
    grid.property("Transform").property("Opacity").setValue(52);
    grid.blendingMode = BlendingMode.MULTIPLY;

    // Masthead top editorial rules
    addPathLine(c, "Top_Rule_Thick", [[140, 82], [1780, 82]], 0x261414, 4, 0, d, 0.04, 0.34);
    addText(c, "Hdr_L", "ARSIP MODEL BISNIS // STUDI KASUS", "CourierNewPS-BoldMT", 23, 0xD61922, 140, 114, 0.06, d, ParagraphJustification.LEFT_JUSTIFY, 45);
    addText(c, "Hdr_R", "VOLUME VS MARGIN", "CourierNewPS-BoldMT", 23, 0x5C4D42, 1780, 114, 0.06, d, ParagraphJustification.RIGHT_JUSTIFY, 45);
    addPathLine(c, "Top_Rule_Thin", [[140, 144], [1780, 144]], 0x261414, 1.5, 0, d, 0.08, 0.38);

    // Broadsheet Title
    var bTitle = addText(c, "Title_Broadsheet", "DUA CARA MAIN BISNIS", "PragmaticaBlack", 60, 0x261414, 140, 206, 0.14, d, ParagraphJustification.LEFT_JUSTIFY);
    setExpoOut(bTitle.property("Transform").property("Position"), 0.14, [140, 240], 0.38, [140, 206]);
    setExpoOut(bTitle.property("Transform").property("Opacity"), 0.14, 0, 0.24, 100);
    addPosterizeTime(bTitle, 12);

    var bSub = addText(c, "Sub_Broadsheet", "Kejar jutaan klien tipis, atau kunci margin raksasa.", "Georgia-Italic", 28, 0x5C4D42, 1780, 210, 0.26, d, ParagraphJustification.RIGHT_JUSTIFY);
    setExpoOut(bSub.property("Transform").property("Opacity"), 0.26, 0, 0.44, 100);
    addPathLine(c, "Title_Divider", [[140, 256], [1780, 256]], 0xCFC5B4, 1.5, 0.12, d, 0.12, 0.44);

    // LEFT COLUMN (x=140..900 -> center 520, y=290..870 -> center 580): MASS VOLUME 1.000.000+ KLIEN
    var leftCard = addRectShape(c, "Left_Mass_Card", 760, 570, 0xEAE3D5, 6, 520, 575, 0.30, d, 0x261414, 2, false, false);
    setExpoOut(leftCard.property("Transform").property("Opacity"), 0.30, 0, 0.48, 100);
    addText(c, "L_Tag", "01 // VOLUME MASSAL", "CourierNewPS-BoldMT", 23, 0x5C4D42, 180, 332, 0.35, d, ParagraphJustification.LEFT_JUSTIFY, 40);
    addText(c, "L_Title", "1.000.000+ USER", "PragmaticaBlack", 44, 0x261414, 180, 386, 0.45, d, ParagraphJustification.LEFT_JUSTIFY);

    // Build ONE single vector layer holding crisp 5x10 mass crowd grid of dots (super fast to render!)
    var dotsLyr = c.layers.addShape();
    dotsLyr.name = "Mass_Crowd_Dots";
    var cols = 12;
    var rows = 5;
    for (var r = 0; r < rows; r++) {
      for (var col = 0; col < cols; col++) {
        var g = dotsLyr.property("Contents").addProperty("ADBE Vector Group");
        var rc = g.property("Contents").addProperty("ADBE Vector Shape - Rect");
        rc.property("Size").setValue([34, 34]);
        rc.property("Roundness").setValue(4);
        g.property("Transform").property("Position").setValue([216 + col * 55 - W * 0.5, 466 + r * 52 - H * 0.5]);
        var fl = g.property("Contents").addProperty("ADBE Vector Graphic - Fill");
        fl.property("Color").setValue(hex(0x261414));
      }
    }
    dotsLyr.inPoint = 1.40;
    dotsLyr.outPoint = d;
    setExpoOut(dotsLyr.property("Transform").property("Opacity"), 1.40, 0, 1.75, 78);

    // Crimson strike-through slashing mass-crowd box -> dimmed margin
    addPathLine(c, "Mass_Slash", [[190, 695], [848, 445]], 0xD61922, 10, 2.20, d, 2.20, 2.55);
    var lNote = addText(c, "L_Note", "Banyak kerumunan, margin tipis per orang.", "Georgia-Italic", 26, 0x5C4D42, 180, 775, 1.80, d, ParagraphJustification.LEFT_JUSTIFY);
    setExpoOut(lNote.property("Transform").property("Opacity"), 1.80, 0, 2.05, 100);

    // Center "VS" badge-less archival typography
    addText(c, "VS_Mark", "VS", "Georgia-Italic", 42, 0x5C4D42, 960, 575, 0.40, d);

    // RIGHT COLUMN (x=1020..1780 -> center 1400, y=290..870 -> center 575): BLOOMBERG L.P. NET PROFIT PILLAR
    var rightCard = addRectShape(c, "Right_Bloomberg_Card", 760, 570, 0xFFFBF4, 6, 1400, 575, 0.35, d, 0xD61922, 2.5, false, false);
    setExpoOut(rightCard.property("Transform").property("Opacity"), 0.35, 0, 0.52, 100);
    addText(c, "R_Tag", "02 // MODEL ELITE", "CourierNewPS-BoldMT", 23, 0xD61922, 1060, 332, 0.40, d, ParagraphJustification.LEFT_JUSTIFY, 40);
    addText(c, "R_Title", "BLOOMBERG L.P.", "PragmaticaBlack", 46, 0x261414, 1060, 386, 0.50, d, ParagraphJustification.LEFT_JUSTIFY);

    // Tall rising crimson profit pillar vs compact dark client dot
    addText(c, "P_Cli_Lbl", "325K KLIEN", "CourierNewPS-BoldMT", 22, 0x261414, 1185, 745, 2.40, d, ParagraphJustification.CENTER_JUSTIFY);
    var cliBar = addRectShape(c, "R_Client_Block", 130, 58, 0x261414, 4, 1185, 712, 2.45, d, null, 0, false, true);
    setExpoOut(cliBar.property("Transform").property("Scale"), 2.45, [100, 0], 2.85, [100, 100]);

    var profBar = addRectShape(c, "R_Profit_Pillar", 220, 272, 0xD61922, 4, 1480, 712, 3.20, d, null, 0, false, true);
    setExpoOut(profBar.property("Transform").property("Scale"), 3.20, [100, 0], 3.95, [100, 100]);
    addText(c, "P_Prof_Val", "#1 PROFIT\nDUNIA", "PragmaticaBlack", 32, 0xFFFDF8, 1480, 576, 3.55, d);

    // Multiply Stabilo callout inside right card bottom measured cleanly to text width (global 9.80s -> local 4.40s)
    var rNote = addText(c, "R_Note", "PROFIT TERBESAR DI DUNIA", "PragmaticaBlack", 30, 0x1A0E0C, 1068, 796, 4.20, d, ParagraphJustification.LEFT_JUSTIFY);
    var rNoteRect = rNote.sourceRectAtTime(4.35, false);
    var rStab = addStabiloStrip(c, "R_Stab", 1066, 774, Math.round(rNoteRect.width + 10), 42, 4.35, 4.88, d, 0xFFF22F);
    setExpoOut(rNote.property("Transform").property("Opacity"), 4.20, 0, 4.35, 100);
    rStab.moveAfter(rNote);

    // Bottom archival thesis strip
    addText(c, "Foot_Thesis", "Margin besar mengalahkan kerumunan volume.", "Georgia-Italic", 31, 0x261414, W * 0.5, 955, 2.60, d);

    return c;
  }

  // =========================================================================
  // PRECOMP 2: Web2B_Bloomberg_Wiki_2560 (10.90 - 15.80s -> 4.90s)
  // Authentic Wikipedia "Bloomberg Terminal -> Pricing" Retina Proof + Exact DOM Stabilo!
  // =========================================================================
  function buildWebBloombergWikiPrecomp(parentFolder, wikiImgItem, lcdRgbItem) {
    var PW = 2560;
    var PH = 1440;
    var d = 5.00;
    var c = app.project.items.addComp("Web2B_Bloomberg_Wiki_2560", PW, PH, 1, d, FPS);
    c.parentFolder = parentFolder;
    c.motionBlur = true;

    var img = c.layers.add(wikiImgItem);
    img.name = "Wiki_Bloomberg_Pricing_Retina";
    img.inPoint = 0;
    img.outPoint = d;

    var warmTint = c.layers.addSolid(hex(0xF8F1E1), "Warm_Editorial_Tint", PW, PH, 1, d);
    warmTint.blendingMode = BlendingMode.MULTIPLY;
    warmTint.property("Transform").property("Opacity").setValue(46);

    // Exact DOM-measured single-line Stabilo highlights!
    // 1) "more than 85 percent of Bloomberg" (x=1197, y=743, w=503, h=34) -> local 0.45 - 1.15s (global 11.35s)
    addStabiloStrip(c, "Stab_85Pct", 1197, 743, 503, 34, 0.45, 1.15, d, 0xFFF22F);

    // 2) "starts at $30,000 per user per" (x=1506, y=795, w=420, h=34) + "year." (x=528, y=847, w=69, h=34) -> local 1.95s (global 12.85s)
    addStabiloStrip(c, "Stab_30K_A", 1506, 795, 420, 34, 1.95, 2.55, d, 0xFFF22F);
    addStabiloStrip(c, "Stab_30K_B", 528, 847, 69, 34, 2.52, 2.75, d, 0xFFF22F);
    addWavyMarker(c, "Wave_30K", 1625, 838, 305, 0xD61922, 6, 2.60, d, 2.60, 2.98, true);

    var subpix = c.layers.add(lcdRgbItem);
    subpix.name = "Subtle_LCD_Screen_Texture";
    subpix.inPoint = 0;
    subpix.outPoint = d;
    subpix.property("Transform").property("Scale").setValue([134, 134]);
    subpix.blendingMode = BlendingMode.MULTIPLY;
    subpix.property("Transform").property("Opacity").setValue(18);

    return c;
  }

  // =========================================================================
  // PRECOMP 3: Web4A_Munger_Essay_2560 (31.90 - 35.50s -> 3.60s)
  // Authentic Editorial Serif Blog Essay: "Buffett and Munger on See's Candies" + 10%/yr quote!
  // =========================================================================
  function buildWebMungerEssayPrecomp(parentFolder, mungerImgItem, lcdRgbItem) {
    var PW = 2560;
    var PH = 1440;
    var d = 3.70;
    var c = app.project.items.addComp("Web4A_Munger_Essay_2560", PW, PH, 1, d, FPS);
    c.parentFolder = parentFolder;
    c.motionBlur = true;

    var img = c.layers.add(mungerImgItem);
    img.name = "Munger_Sees_Essay_Retina";
    img.inPoint = 0;
    img.outPoint = d;

    var warmTint = c.layers.addSolid(hex(0xF8F1E1), "Warm_Editorial_Tint", PW, PH, 1, d);
    warmTint.blendingMode = BlendingMode.MULTIPLY;
    warmTint.property("Transform").property("Opacity").setValue(46);

    // 1) "Buffett and Munger on See's Candies" (x=620, y=209, w=591, h=42) -> local 0.35s (global 32.25s)
    addStabiloStrip(c, "Stab_Headline", 620, 209, 591, 42, 0.35, 1.00, d, 0xFFF22F);
    addWavyMarker(c, "Wave_Sees_Head", 972, 260, 240, 0xD61922, 6, 1.05, d, 1.05, 1.38, true);

    // 2) "raise prices 10% a" (x=1202, y=476, w=215, h=30) + "year and no one cared." (x=620, y=517, w=267, h=30) -> local 1.85s (global 33.75s)
    addStabiloStrip(c, "Stab_Raise10_A", 1202, 476, 215, 30, 1.85, 2.25, d, 0xFFF22F);
    addStabiloStrip(c, "Stab_Raise10_B", 620, 517, 267, 30, 2.20, 2.72, d, 0xFFF22F);

    var subpix = c.layers.add(lcdRgbItem);
    subpix.name = "Subtle_LCD_Screen_Texture";
    subpix.inPoint = 0;
    subpix.outPoint = d;
    subpix.property("Transform").property("Scale").setValue([134, 134]);
    subpix.blendingMode = BlendingMode.MULTIPLY;
    subpix.property("Transform").property("Opacity").setValue(18);

    return c;
  }

  // =========================================================================
  // PRECOMP 4: Web4C_SBO_Chart_2560 (38.95 - 45.00s -> 6.05s)
  // Real SBO Headline ("consistently raised prices every year, 17%!") + Snaps Down to 1973-1983 Price Increase Bars!
  // =========================================================================
  function buildWebSBOChartPrecomp(parentFolder, sboImgItem, lcdRgbItem) {
    var PW = 2560;
    var PH = 1440;
    var d = 6.15;
    var c = app.project.items.addComp("Web4C_SBO_Chart_2560", PW, PH, 1, d, FPS);
    c.parentFolder = parentFolder;
    c.motionBlur = true;

    var img = c.layers.add(sboImgItem);
    img.name = "SBO_Sees_Price_Chart_Retina";
    img.inPoint = 0;
    img.outPoint = d;

    var warmTint = c.layers.addSolid(hex(0xF8F1E1), "Warm_Editorial_Tint", PW, PH, 1, d);
    warmTint.blendingMode = BlendingMode.MULTIPLY;
    warmTint.property("Transform").property("Opacity").setValue(46);

    // 1) "See's Candies" (x=1951, y=77, w=271, h=48) -> local 0.35s (global 39.30s)
    addStabiloStrip(c, "Stab_Sees_SBO", 1951, 77, 271, 48, 0.30, 0.78, d, 0xFFF22F);

    // 2) "consistently raised prices every year" (x=304, y=137, w=711, h=48) -> local 0.75s (global 39.70s)
    addStabiloStrip(c, "Stab_RaisedEveryYr", 304, 137, 711, 48, 0.75, 1.45, d, 0xFFF22F);

    // 3) "as high as 17%!" (x=1752, y=137, w=292, h=48) -> local 1.50s (global 40.45s)
    addStabiloStrip(c, "Stab_17Pct", 1752, 137, 292, 48, 1.50, 2.02, d, 0xFFF22F);
    addWavyMarker(c, "Wave_17Pct", 1748, 196, 300, 0xD61922, 8, 1.80, d, 1.80, 2.18, true);

    // 4) Tactile crimson pen callout underlining "PRICE INCREASE" chart legend bottom (x=1092, y=1385, w=255) -> local 3.25s (global 42.20s)
    addWavyMarker(c, "Wave_Chart_Legend", 1092, 1402, 255, 0xD61922, 8, 3.25, d, 3.25, 3.70, true);

    var subpix = c.layers.add(lcdRgbItem);
    subpix.name = "Subtle_LCD_Screen_Texture";
    subpix.inPoint = 0;
    subpix.outPoint = d;
    subpix.property("Transform").property("Scale").setValue([134, 134]);
    subpix.blendingMode = BlendingMode.MULTIPLY;
    subpix.property("Transform").property("Opacity").setValue(18);

    return c;
  }

  // =========================================================================
  // PRECOMP 5: S5_PricingPower_Card (45.00 - 48.375s -> 3.375s)
  // Zero-Badge Warm Obsidian Closing Verdict Card!
  // =========================================================================
  function buildPricingPowerCard(parentFolder) {
    var d = 3.45;
    var c = app.project.items.addComp("S5_PricingPower_Card", W, H, 1, d, FPS);
    c.parentFolder = parentFolder;
    c.motionBlur = true;

    c.layers.addSolid(hex(0x0E0B09), "Warm_Obsidian_BG", W, H, 1, d);
    addRectShape(c, "Card_Border", 1620, 750, null, 0, 960, 540, 0, d, 0x3A312A, 2, false, false);
    addArchivalCorners(c, "CardCorner", 150, 165, 1770, 915, 0x9E9180, 38, 0, d);

    // Pure restrained archival corner metadata (STRICT ZERO BADGE!)
    addText(c, "Card_Hdr_L", "KESIMPULAN // LEVERAGE TERBESAR", "CourierNewPS-BoldMT", 23, 0xA89E92, 190, 212, 0, d, ParagraphJustification.LEFT_JUSTIFY, 45);
    addText(c, "Card_Hdr_R", "PRICING", "CourierNewPS-BoldMT", 23, 0xD61922, 1730, 212, 0, d, ParagraphJustification.RIGHT_JUSTIFY, 45);

    var kicker = addText(c, "Card_Kicker", "ATURAN SATU KEPUTUSAN", "Pragmatica-Bold", 40, 0xD8CEC0, W * 0.5, 380, 0.12, d, ParagraphJustification.CENTER_JUSTIFY, 40);
    setExpoOut(kicker.property("Transform").property("Position"), 0.12, [W * 0.5, 412], 0.36, [W * 0.5, 380]);
    setExpoOut(kicker.property("Transform").property("Opacity"), 0.12, 0, 0.24, 100);
    addPosterizeTime(kicker, 12);

    var hero = addText(c, "Card_Hero", "PRICING POWER.", "PragmaticaBlack", 114, 0xFFFFFF, W * 0.5, 518, 0.35, d);
    var hRect = hero.sourceRectAtTime(0.55, false);
    var hw = Math.round(hRect.width + 20);
    addGlow(hero, 58, 30, 0.36);
    setExpoOut(hero.property("Transform").property("Position"), 0.35, [W * 0.5, 562], 0.62, [W * 0.5, 518]);
    setExpoOut(hero.property("Transform").property("Opacity"), 0.35, 0, 0.48, 100);
    addPosterizeTime(hero, 12);

    // Centered crimson wavy brush underline
    addWavyMarker(c, "Card_Wave", Math.round(W * 0.5 - hw * 0.5), 590, hw, 0xD61922, 11, 0.72, d, 0.72, 1.15, true);

    // Lands cleanly on "Sama dengan Coca-Cola." (global 46.95s -> local 1.95s)
    var sub = addText(c, "Card_Sub", "See's Candies  /  Bloomberg  /  Coca-Cola.", "Georgia-Italic", 44, 0xF5D94E, W * 0.5, 706, 1.92, d);
    setExpoOut(sub.property("Transform").property("Position"), 1.92, [W * 0.5, 736], 2.22, [W * 0.5, 706]);
    setExpoOut(sub.property("Transform").property("Opacity"), 1.92, 0, 2.08, 100);

    return c;
  }

  try {
    app.beginSuppressDialogs();
    try {
      var lfClear = new File(LOG_FILE);
      if (lfClear.exists) lfClear.remove();
    } catch (ec) {}
    log("START Hydrogen Director Version Native AE 2024 Build (24fps, 12fps On-2s Type, Side-by-Side + 3D Web Optical Blur)");
    var proj = app.project;

    var fFootage = proj.items.addFolder("01_Footage");
    var fPrecomps = proj.items.addFolder("02_Precomps");
    var fMain = proj.items.addFolder("03_Main");

    function imp(rel) {
      var it = proj.importFile(new ImportOptions(new File(rel)));
      it.parentFolder = fFootage;
      return it;
    }

    var srcItem = imp(PROJ_DIR + "/source.mp4");
    var bedItem = imp(AE_DIR + "/bed_clean.wav");
    var paperItem = imp(AE_DIR + "/rc_graph_paper.png");
    var lcdRgbItem = imp(AE_DIR + "/lcd_rgb_triad_1920x1080.png");
    var vigItem = imp(AE_DIR + "/vignette_61.png");
    var bShadeItem = imp(AE_DIR + "/bottom_shade.png");
    var wikiImgItem = imp(AE_DIR + "/web_bloomberg_pricing_clean.png");
    var mungerImgItem = imp(AE_DIR + "/web_munger_sees_clean.png");
    var sboImgItem = imp(AE_DIR + "/web_sbo_chart_clean.png");

    var s2aComp = buildDensityBroadsheetPrecomp(fPrecomps, paperItem);
    var web2BComp = buildWebBloombergWikiPrecomp(fPrecomps, wikiImgItem, lcdRgbItem);
    var web4AComp = buildWebMungerEssayPrecomp(fPrecomps, mungerImgItem, lcdRgbItem);
    var web4CComp = buildWebSBOChartPrecomp(fPrecomps, sboImgItem, lcdRgbItem);
    var s5CardComp = buildPricingPowerCard(fPrecomps);

    var main = proj.items.addComp("Timothy_PricingPower_Hydrogen_16x9", W, H, 1, DUR, FPS);
    main.parentFolder = fMain;
    main.motionBlur = true;
    main.shutterAngle = 180;

    // --- AUDIO BED (1 clean speech-ducked BGM + 38 synced SFX; dry podcast voice +4.5 dB) ---
    var bedLyr = main.layers.add(bedItem);
    bedLyr.name = "Audio_BGM_And_Vintage_SFX";
    try { bedLyr.property("Audio").property("Audio Levels").setValue([-1.0, -1.0]); } catch (e) {}

    // --- BASE VIDEO: Ferry Irwandi x Timothy Ronald ---
    var baseVid = main.layers.add(srcItem);
    baseVid.name = "Podcast_TalkingHead_Master";
    try { baseVid.property("Audio").property("Audio Levels").setValue([4.5, 4.5]); } catch (e) {}
    baseVid.property("Transform").property("Anchor Point").setValue([710, 320]);
    baseVid.property("Transform").property("Position").setValue([710, 320]);
    addWarmGrade(baseVid);
    setGlideKeys(baseVid.property("Transform").property("Scale"), [
      [0.0, [103, 103]],
      [5.40, [108, 108]],
      [15.80, [105, 105]],
      [19.65, [110, 110]],
      [22.83, [103, 103]],
      [29.50, [107, 107]],
      [31.90, [112, 112]],
      [35.50, [102, 102]],
      [38.95, [107, 107]]
    ]);

    // Soft feathered warm-obsidian right backdrop ONLY during Side-by-Side Scenes (0.00-5.40s & 23.40-29.50s)
    // Melts out-of-focus shoulder tip cleanly into dark editorial typography space with ZERO roto halos!
    var sideMaskSolid = main.layers.addSolid(hex(0x0E0B09), "SidePanel_Feather_Backdrop", W, H, 1, DUR);
    var sm = sideMaskSolid.property("Masks").addProperty("ADBE Mask Atom");
    sm.maskMode = MaskMode.ADD;
    var shSide = new Shape();
    shSide.vertices = [[1130, -80], [W + 120, -80], [W + 120, H + 80], [1130, H + 80]];
    shSide.closed = true;
    sm.property("Mask Path").setValue(shSide);
    sm.property("Mask Feather").setValue([250, 0]);
    setHoldKeys(sideMaskSolid.property("Transform").property("Opacity"), [
      [0.0, 94],
      [5.40, 0],
      [23.35, 94],
      [29.50, 0]
    ]);

    var vigLyr = main.layers.add(vigItem);
    vigLyr.name = "Studio_Vignette";
    vigLyr.property("Transform").property("Opacity").setValue(52);

    // Bottom shade ONLY when centered lower-third captions are visible (15.80-19.65s, 29.50-31.90s, 35.50-38.95s)
    var botShade = main.layers.add(bShadeItem);
    botShade.name = "Bottom_Caption_Shade";
    setHoldKeys(botShade.property("Transform").property("Opacity"), [
      [0.0, 0],
      [15.80, 78],
      [19.65, 0],
      [29.50, 78],
      [31.90, 0],
      [35.50, 78],
      [38.95, 0]
    ]);

    // ================= BEAT 1 (0.00 - 5.40s): SIDE-BY-SIDE EDITORIAL STACK ON RIGHT (TRUE 12FPS ON-2S!) =================
    var rx = 1175;
    var b1Eye = addText(main, "B1_Eyebrow", "01 // PRINSIP BISNIS", "CourierNewPS-BoldMT", 23, 0xD61922, rx, 365, 0.20, 5.40, ParagraphJustification.LEFT_JUSTIFY, 40);
    setExpoOut(b1Eye.property("Transform").property("Opacity"), 0.20, 0, 0.32, 100);
    addPosterizeTime(b1Eye, 12);

    var b1Pre = addText(main, "B1_Tanpa", "TANPA", "Pragmatica-Bold", 38, 0xD8CEC0, rx, 422, 0.35, 5.40, ParagraphJustification.LEFT_JUSTIFY, 35);
    setExpoOut(b1Pre.property("Transform").property("Position"), 0.35, [rx, 456], 0.56, [rx, 422]);
    setExpoOut(b1Pre.property("Transform").property("Opacity"), 0.35, 0, 0.43, 100);
    addPosterizeTime(b1Pre, 12);

    var b1Num = addText(main, "B1_1Juta", "1 JUTA", "PragmaticaBlack", 104, 0xFFFBF2, rx, 502, 2.65, 5.40, ParagraphJustification.LEFT_JUSTIFY);
    addDropShadow(b1Num, 225, 6, 16);
    setExpoOut(b1Num.property("Transform").property("Position"), 2.65, [rx, 546], 2.86, [rx, 502]);
    setExpoOut(b1Num.property("Transform").property("Opacity"), 2.65, 0, 2.73, 100);
    addPosterizeTime(b1Num, 12);
    var r1Juta = b1Num.sourceRectAtTime(2.95, false);

    var b1Cust = addText(main, "B1_Customer", "CUSTOMER", "PragmaticaBlack", 84, 0xFFF22F, rx, 594, 2.95, 5.40, ParagraphJustification.LEFT_JUSTIFY);
    addGlow(b1Cust, 55, 22, 0.45);
    addDropShadow(b1Cust, 225, 6, 16);
    setExpoOut(b1Cust.property("Transform").property("Position"), 2.95, [rx, 638], 3.16, [rx, 594]);
    setExpoOut(b1Cust.property("Transform").property("Opacity"), 2.95, 0, 3.03, 100);
    addPosterizeTime(b1Cust, 12);
    var rCust = b1Cust.sourceRectAtTime(3.25, false);

    // Exact measured crimson wavy strike-throughs across both words
    addWavyMarker(main, "B1_Strike_A", rx - 8, 504, Math.round(r1Juta.width + 18), 0xD61922, 12, 3.55, 5.40, 3.55, 3.82, true);
    addWavyMarker(main, "B1_Strike_B", rx - 8, 596, Math.round(rCust.width + 18), 0xD61922, 12, 3.70, 5.40, 3.70, 3.98, true);

    var b1Note = addText(main, "B1_Note", "Fokus margin, bukan volume massal.", "Georgia-Italic", 28, 0xA89E92, rx, 668, 3.90, 5.40, ParagraphJustification.LEFT_JUSTIFY);
    setExpoOut(b1Note.property("Transform").property("Opacity"), 3.90, 0, 4.10, 100);

    // ================= BEAT 2A (5.40 - 10.90s): ARCHIVAL BROADSHEET 2-COLUMN DENSITY COMPARISON =================
    var s2aLyr = main.layers.add(s2aComp);
    s2aLyr.name = "S2A_Density_Broadsheet_Page";
    s2aLyr.startTime = 5.40;
    s2aLyr.inPoint = 5.40;
    s2aLyr.outPoint = 10.90;
    s2aLyr.motionBlur = true;
    setGlideKeys(s2aLyr.property("Transform").property("Scale"), [[5.40, [100.0, 100.0]], [10.90, [103.5, 103.5]]]);

    var s2aVig = main.layers.add(vigItem);
    s2aVig.name = "S2A_Vig";
    s2aVig.inPoint = 5.40;
    s2aVig.outPoint = 10.90;
    s2aVig.property("Transform").property("Opacity").setValue(44);

    // ================= SHARED NATIVE AE 3D CAMERA (Static Angles + Gentle Living Drift + Snap Scroll!) =================
    var cam = main.layers.addCamera("Studio_3D_Camera_35mm", [W / 2, H / 2]);
    cam.property("Camera Options").property("Zoom").setValue(1866);
    cam.property("Camera Options").property("Depth of Field").setValue(1);
    cam.property("Camera Options").property("Blur Level").setValue(165);
    cam.property("Transform").property("Position").setValue([960, 540, -1866]);
    cam.property("Transform").property("Point of Interest").setValue([960, 540, 0]);
    cam.property("Transform").property("Position").expression =
      "var p = value; if ((time >= 10.90 && time < 15.80) || (time >= 31.90 && time < 35.50) || (time >= 38.95 && time < 45.00)) { p + (wiggle(0.45, 3.5) - value); } else { p; }";

    setHoldKeys(cam.property("Camera Options").property("Aperture"), [
      [0.0, 0],
      [10.90, 225],
      [15.80, 0],
      [31.90, 220],
      [35.50, 0],
      [38.95, 225],
      [45.00, 0]
    ]);

    // 1:1 Linear Focus Distance tracking subtle Z motion (Formula: FocusDistance = 1866 + Layer.Position.Z)
    var fd = cam.property("Camera Options").property("Focus Distance");
    fd.setValueAtTime(10.90, 1526); // 2B Web Z = -340 -> -385
    fd.setValueAtTime(15.80, 1481);
    fd.setValueAtTime(31.90, 1336); // 4A Web Z = -530 -> -580
    fd.setValueAtTime(35.50, 1286);
    fd.setValueAtTime(38.95, 1966); // 4C Web Z = +100 -> +60 (41.35) -> snap into -130 (41.59) -> -165 (45.00)
    fd.setValueAtTime(41.35, 1926);
    fd.setValueAtTime(41.59, 1736);
    fd.setValueAtTime(45.00, 1701);
    try {
      fd.setInterpolationTypeAtKey(1, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
      fd.setInterpolationTypeAtKey(2, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.HOLD);
      fd.setInterpolationTypeAtKey(3, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
      fd.setInterpolationTypeAtKey(4, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.HOLD);
      fd.setInterpolationTypeAtKey(5, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
      fd.setTemporalEaseAtKey(6, makeEase(1, 0, 14), makeEase(1, 0, 14));
      fd.setTemporalEaseAtKey(7, makeEase(1, 0, 90), makeEase(1, 0, 14));
      fd.setInterpolationTypeAtKey(8, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
    } catch (efd) {}

    // ================= BEAT 2B (10.90 - 15.80s): REAL WIKIPEDIA BLOOMBERG_TERMINAL 3D OPTICAL WEB =================
    var bg2B = main.layers.addSolid(hex(0x14100C), "S2B_Backdrop", W, H, 1, 4.90);
    bg2B.startTime = 10.90;

    var web2B = main.layers.add(web2BComp);
    web2B.name = "S2B_Web_Bloomberg_Wiki_3D";
    web2B.startTime = 10.90;
    web2B.inPoint = 10.90;
    web2B.outPoint = 15.80;
    web2B.threeDLayer = true;
    web2B.motionBlur = true;
    // Static locked editorial tilt (ZERO rotation keyframes!)
    web2B.property("Transform").property("X Rotation").setValue(11.5);
    web2B.property("Transform").property("Y Rotation").setValue(-6.0);
    web2B.property("Transform").property("Z Rotation").setValue(-0.8);
    var p2B = web2B.property("Transform").property("Position");
    p2B.setValueAtTime(10.90, [960, 540, -340]);
    p2B.setValueAtTime(15.80, [960, 540, -385]);
    // Gentle rightward reading drift along focal plane with full left margin on "Pricing / Sales / year."
    var anc2B = web2B.property("Transform").property("Anchor Point");
    anc2B.setValueAtTime(10.90, [1135, 742, 0]);
    anc2B.setValueAtTime(15.80, [1175, 766, 0]);

    addTiltShiftFocusBand(main, "S2B_TiltShift_Blur", 10.90, 15.80, 310, 740, 16, 150);

    var vig2B = main.layers.add(vigItem);
    vig2B.name = "S2B_Web_Vig";
    vig2B.inPoint = 10.90;
    vig2B.outPoint = 15.80;
    vig2B.property("Transform").property("Opacity").setValue(58);

    // ================= BEAT 2C (15.80 - 19.65s): TIMOTHY DOUBLE PUNCH =================
    addLightLeak(main, "S2C_LightLeak", 15.80);
    var b2cK = addText(main, "S2C_Kicker", "CUMA 325.000 KLIEN - PROFIT TERTINGGI DI DUNIA", "CourierNewPS-BoldMT", 25, 0xF5D94E, W * 0.5, 768, 15.95, 19.65, ParagraphJustification.CENTER_JUSTIFY, 28);
    setExpoOut(b2cK.property("Transform").property("Opacity"), 15.95, 0, 16.12, 100);
    addPosterizeTime(b2cK, 12);

    addWordRow(main, "S2C_Main", "KARENA HARGANYA MAHAL.", [17.18, 17.42, 17.85], "PragmaticaBlack", 80, ["harganya", "mahal"], 858, 19.65, 42, true, true);
    addWavyMarker(main, "S2C_Wave", 730, 916, 740, 0xD61922, 11, 17.55, 19.65, 17.55, 17.90, true);

    // ================= BEAT 3 (19.65 - 31.90s): FERRY REACTION -> SIDE-BY-SIDE 3 LEVERS -> PAYOFF =================
    addLightLeak(main, "S3_LightLeak", 19.65);
    // Notice 19.65 - 23.35s preserves Ferry Irwandi's genuine reaction smile cleanly with ZERO text clutter!

    // Side-by-Side 3-Lever Stack on Right (23.35 - 29.50s)
    var b3H = addText(main, "B3_Hdr", "02 // LEVERAGE BISNIS", "CourierNewPS-BoldMT", 23, 0xD61922, rx, 342, 23.40, 29.50, ParagraphJustification.LEFT_JUSTIFY, 40);
    setExpoOut(b3H.property("Transform").property("Opacity"), 23.40, 0, 23.54, 100);
    addPosterizeTime(b3H, 12);

    var lv1 = addText(main, "B3_Lev1", "01  OPERASIONAL", "Pragmatica-Bold", 42, 0x8F8478, rx, 426, 25.55, 29.50, ParagraphJustification.LEFT_JUSTIFY);
    setExpoOut(lv1.property("Transform").property("Position"), 25.55, [rx, 456], 25.76, [rx, 426]);
    setExpoOut(lv1.property("Transform").property("Opacity"), 25.55, 0, 25.63, 100);
    addPosterizeTime(lv1, 12);

    var lv2 = addText(main, "B3_Lev2", "02  VOLUME", "Pragmatica-Bold", 42, 0x8F8478, rx, 492, 26.05, 29.50, ParagraphJustification.LEFT_JUSTIFY);
    setExpoOut(lv2.property("Transform").property("Position"), 26.05, [rx, 522], 26.26, [rx, 492]);
    setExpoOut(lv2.property("Transform").property("Opacity"), 26.05, 0, 26.13, 100);
    addPosterizeTime(lv2, 12);

    var lv3 = addText(main, "B3_Lev3_PRICING", "03  PRICING", "PragmaticaBlack", 84, 0xFFF22F, rx, 594, 27.15, 29.50, ParagraphJustification.LEFT_JUSTIFY);
    addGlow(lv3, 55, 24, 0.45);
    addDropShadow(lv3, 225, 6, 16);
    setExpoOut(lv3.property("Transform").property("Position"), 27.15, [rx, 638], 27.36, [rx, 594]);
    setExpoOut(lv3.property("Transform").property("Opacity"), 27.15, 0, 27.23, 100);
    addPosterizeTime(lv3, 12);
    var rLv3 = lv3.sourceRectAtTime(27.50, false);

    addWavyMarker(main, "B3_Wave", rx, 650, Math.round(rLv3.width + 12), 0xD61922, 11, 27.50, 29.50, 27.50, 27.84, true);

    var b3Sub = addText(main, "B3_Note", "Leverage paling besar.", "Georgia-Italic", 28, 0xD8CEC0, rx, 704, 27.80, 29.50, ParagraphJustification.LEFT_JUSTIFY);
    setExpoOut(b3Sub.property("Transform").property("Opacity"), 27.80, 0, 27.98, 100);

    // Center payoff bottom-third (29.50 - 31.90s)
    addWordRow(main, "B3_End", "MENGUBAH SEMUANYA", [29.65, 30.40], "PragmaticaBlack", 80, ["semuanya"], 858, 31.90, 42, true, true);

    // ================= BEAT 4A (31.90 - 35.50s): REAL EDITORIAL ESSAY ("Buffett and Munger on See's Candies") =================
    var bg4A = main.layers.addSolid(hex(0x14100C), "S4A_Backdrop", W, H, 1, 3.60);
    bg4A.startTime = 31.90;

    var web4A = main.layers.add(web4AComp);
    web4A.name = "S4A_Web_Munger_Essay_3D";
    web4A.startTime = 31.90;
    web4A.inPoint = 31.90;
    web4A.outPoint = 35.50;
    web4A.threeDLayer = true;
    web4A.motionBlur = true;
    web4A.property("Transform").property("X Rotation").setValue(12.0);
    web4A.property("Transform").property("Y Rotation").setValue(-6.5);
    web4A.property("Transform").property("Z Rotation").setValue(-0.8);
    var p4A = web4A.property("Transform").property("Position");
    p4A.setValueAtTime(31.90, [960, 540, -530]);
    p4A.setValueAtTime(35.50, [960, 540, -580]);
    // Living reading drift on headline (31.90-33.55s) -> fast 0.18s pure vertical snap down onto Munger 10%/yr quote (33.73-35.50s)!
    var anc4A = web4A.property("Transform").property("Anchor Point");
    anc4A.setValueAtTime(31.90, [895, 225, 0]);
    anc4A.setValueAtTime(33.55, [928, 232, 0]);
    anc4A.setValueAtTime(33.73, [940, 492, 0]);
    anc4A.setValueAtTime(35.50, [982, 502, 0]);
    try {
      anc4A.setInterpolationTypeAtKey(1, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
      anc4A.setTemporalEaseAtKey(2, makeEase(3, 0, 14), makeEase(3, 0, 14));
      anc4A.setTemporalEaseAtKey(3, makeEase(3, 0, 90), makeEase(3, 0, 14));
      anc4A.setInterpolationTypeAtKey(4, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
    } catch (ea4a) {}

    addTiltShiftFocusBand(main, "S4A_TiltShift_Blur", 31.90, 35.50, 260, 790, 16, 145);

    var vig4A = main.layers.add(vigItem);
    vig4A.name = "S4A_Web_Vig";
    vig4A.inPoint = 31.90;
    vig4A.outPoint = 35.50;
    vig4A.property("Transform").property("Opacity").setValue(58);

    // ================= BEAT 4B (35.50 - 38.95s): REAL WIDE 2-SHOT CHALKBOARD CUTAWAY =================
    addLightLeak(main, "S4B_LightLeak", 35.50);
    addWordRow(main, "S4B_L1", "OPERASIONAL BISNIS:", [36.95, 37.30], "PragmaticaBlack", 58, [], 776, 38.95, 30, true, true);
    addWordRow(main, "S4B_L2", "BEBAS TERSERAH", [37.70, 38.10], "PragmaticaBlack", 88, ["bebas"], 866, 38.95, 42, true, true);

    // ================= BEAT 4C (38.95 - 45.00s): SBO SENTENCE -> SNAPPY VERTICAL SNAP ONTO 1973-1983 PRICE CHART! =================
    var bg4C = main.layers.addSolid(hex(0xF6F0E3), "S4C_Warm_Paper_Backdrop", W, H, 1, 6.05);
    bg4C.startTime = 38.95;

    var web4C = main.layers.add(web4CComp);
    web4C.name = "S4C_Web_SBO_Chart_3D";
    web4C.startTime = 38.95;
    web4C.inPoint = 38.95;
    web4C.outPoint = 45.00;
    web4C.threeDLayer = true;
    web4C.motionBlur = true;
    // Gentle editorial tilt so BOTH margins of "See's Candies / 17%!" + full 1973-1983 chart fit edge-to-edge cleanly
    web4C.property("Transform").property("X Rotation").setValue(11.0);
    web4C.property("Transform").property("Y Rotation").setValue(4.2);
    web4C.property("Transform").property("Z Rotation").setValue(0.6);

    // Z zoom: Z=+100..+60 frames symmetric x=1263 column with BOTH margins visible ("The annual..." through "See's Candies"), then snaps into -130..-165!
    var p4C = web4C.property("Transform").property("Position");
    p4C.setValueAtTime(38.95, [960, 540, 100]);
    p4C.setValueAtTime(41.35, [960, 540, 60]);
    p4C.setValueAtTime(41.59, [960, 540, -130]);
    p4C.setValueAtTime(45.00, [960, 540, -165]);
    try {
      p4C.setInterpolationTypeAtKey(1, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
      p4C.setTemporalEaseAtKey(2, makeEase(3, 0, 14), makeEase(3, 0, 14));
      p4C.setTemporalEaseAtKey(3, makeEase(3, 0, 90), makeEase(3, 0, 14));
      p4C.setInterpolationTypeAtKey(4, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
    } catch (ep4c) {}

    // Anchor Point: exact geometric midpoint x=1255..1270 ("See's Candies" & "17%!" fully framed!) -> snap down onto 1973-1983 chart + legend!
    var anc4C = web4C.property("Transform").property("Anchor Point");
    anc4C.setValueAtTime(38.95, [1252, 480, 0]);
    anc4C.setValueAtTime(41.35, [1270, 490, 0]);
    anc4C.setValueAtTime(41.59, [1245, 895, 0]);
    anc4C.setValueAtTime(45.00, [1272, 908, 0]);
    try {
      anc4C.setInterpolationTypeAtKey(1, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
      anc4C.setTemporalEaseAtKey(2, makeEase(3, 0, 14), makeEase(3, 0, 14));
      anc4C.setTemporalEaseAtKey(3, makeEase(3, 0, 90), makeEase(3, 0, 14));
      anc4C.setInterpolationTypeAtKey(4, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
    } catch (ea4c) {}

    // Crisp center focus band spanning headline, bars & legend while top/bottom vignette softly
    addTiltShiftFocusBand(main, "S4C_TiltShift_Blur", 38.95, 45.00, 120, 985, 15, 145);

    var vig4C = main.layers.add(vigItem);
    vig4C.name = "S4C_Web_Vig";
    vig4C.inPoint = 38.95;
    vig4C.outPoint = 45.00;
    vig4C.property("Transform").property("Opacity").setValue(56);

    // ================= BEAT 5 (45.00 - 48.375s): ZERO-BADGE WARM OBSIDIAN VERDICT CARD =================
    var s5Lyr = main.layers.add(s5CardComp);
    s5Lyr.name = "S5_PricingPower_Page";
    s5Lyr.startTime = 45.00;
    s5Lyr.inPoint = 45.00;
    s5Lyr.outPoint = DUR;
    s5Lyr.motionBlur = true;
    setGlideKeys(s5Lyr.property("Transform").property("Scale"), [[45.00, [100.0, 100.0]], [DUR, [104.0, 104.0]]]);
    addLightLeak(main, "S5_LightLeak", 45.00);

    // Discreet bottom-right ixtaworks studio watermark
    var wmLyr = addText(main, "Watermark_ixtaworks", "ixtaworks", "Pragmatica-Bold", 30, 0xFFFDF8, W - 54, H - 42, 0, DUR - 0.30, ParagraphJustification.RIGHT_JUSTIFY);
    wmLyr.property("Transform").property("Opacity").setValue(74);
    addDropShadow(wmLyr, 195, 2, 8, 0x000000);

    // Smooth ending fade to black (48.075 -> 48.375s)
    var fadeOut = main.layers.addSolid(hex(0x000000), "Fade_Out_Black", W, H, 1, 0.35);
    fadeOut.startTime = DUR - 0.35;
    setWhipKeys(fadeOut.property("Transform").property("Opacity"), [[DUR - 0.30, 0], [DUR, 100]]);

    proj.save(new File(OUT_AEP));
    log("SUCCESS: Saved " + OUT_AEP + " (" + main.numLayers + " layers in Main Comp)");
    proj.close(CloseOptions.DO_NOT_SAVE_CHANGES);
  } catch (err) {
    log("ERROR line " + err.line + ": " + err.toString());
  } finally {
    try { app.endSuppressDialogs(false); } catch (e2) {}
    app.quit();
  }
})();
