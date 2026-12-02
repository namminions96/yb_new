/*  ============================================================================
    ae_camera_auto.jsx  —  Gán chuyển động camera hàng loạt trong After Effects
    Dự án DOM

    VÌ SAO CẦN: video tham chiếu dài 24 phút có 710 shot, 85% shot có pan hoặc
    zoom. Keyframe tay từng shot là không khả thi. Script này gán sẵn chuyển
    động cho mọi comp được chọn, theo đúng biên độ đã đo được từ video gốc:
        push-in / pull-out : 3–11%   (trung bình ~5%)
        pan ngang / dọc    : 1.5–4%  chiều rộng khung
        ease in-out        : luôn luôn, không bao giờ tuyến tính

    DÙNG:
      1. Trong AE, chọn một hoặc nhiều comp ở panel Project.
      2. File > Scripts > Run Script File... > chọn file này.
      3. Chọn chế độ trong hộp thoại rồi bấm "Gán chuyển động".

    HAI CHẾ ĐỘ:
      - PHẲNG      : thêm 1 Adjustment Layer có effect Transform, animate cả shot.
                     Nhanh, hợp với shot hội thoại tĩnh.
      - PARALLAX   : animate trực tiếp từng layer với hệ số độ sâu lấy từ thứ tự
                     lớp (lớp dưới cùng = xa nhất, chạy chậm nhất). Đây là thứ
                     tạo ảo giác 3D trên asset phẳng.

    LƯU Ý: script dùng tên thuộc tính tiếng Anh. Nếu AE của bạn chạy giao diện
    ngôn ngữ khác, bật "Allow Scripts to Write Files and Access Network" và
    dùng bản AE tiếng Anh, hoặc sửa các chuỗi tên ở hàm getProp().
    ========================================================================= */

(function () {
    "use strict";

    // ---- Biên độ chuyển động, đo từ video tham chiếu ----------------------
    var CFG = {
        zoomMin: 0.03,       // 3%
        zoomMax: 0.09,       // 9%
        panMin: 0.015,       // 1.5% chiều rộng
        panMax: 0.040,       // 4.0%
        easeIn: 55,          // % influence
        easeOut: 70,
        parallaxFar: 0.35,   // lớp xa nhất chỉ chạy 35% biên độ
        parallaxNear: 1.25   // lớp gần nhất chạy 125%
    };

    var MOVES = ["push", "pull", "panL", "panR", "pushPanL", "pushPanR", "riseUp"];
    var lastMove = -1;

    // ---------------------------------------------------------------- utils
    function rnd(a, b) { return a + Math.random() * (b - a); }

    function pickMove() {
        var i = Math.floor(Math.random() * MOVES.length);
        if (i === lastMove) { i = (i + 1) % MOVES.length; }
        lastMove = i;
        return MOVES[i];
    }

    function getProp(group, names) {
        for (var i = 0; i < names.length; i++) {
            try {
                var p = group.property(names[i]);
                if (p) { return p; }
            } catch (e) { /* thử tên tiếp theo */ }
        }
        return null;
    }

    function easeKeys(prop, dims) {
        var inE = [], outE = [], i;
        for (i = 0; i < dims; i++) {
            inE.push(new KeyframeEase(0, CFG.easeIn));
            outE.push(new KeyframeEase(0, CFG.easeOut));
        }
        for (i = 1; i <= prop.numKeys; i++) {
            try {
                prop.setTemporalEaseAtKey(i, inE, outE);
                prop.setInterpolationTypeAtKey(i, KeyframeInterpolationType.BEZIER,
                                                  KeyframeInterpolationType.BEZIER);
            } catch (e) { /* bỏ qua key không ease được */ }
        }
    }

    /* Trả về {scaleEnd, dx, dy} theo loại chuyển động và biên độ gốc. */
    function moveVector(move, w, h) {
        var z = rnd(CFG.zoomMin, CFG.zoomMax);
        var p = rnd(CFG.panMin, CFG.panMax);
        switch (move) {
            case "push":     return { s: 1 + z,  dx: 0,      dy: 0 };
            case "pull":     return { s: 1 - z,  dx: 0,      dy: 0 };
            case "panL":     return { s: 1.02,   dx: w * p,  dy: 0 };
            case "panR":     return { s: 1.02,   dx: -w * p, dy: 0 };
            case "pushPanL": return { s: 1 + z,  dx: w * p * 0.6,  dy: 0 };
            case "pushPanR": return { s: 1 + z,  dx: -w * p * 0.6, dy: 0 };
            case "riseUp":   return { s: 1 + z * 0.6, dx: 0, dy: h * p * 0.8 };
        }
        return { s: 1 + z, dx: 0, dy: 0 };
    }

    // ------------------------------------------------- chế độ PHẲNG
    function applyFlat(comp) {
        var w = comp.width, h = comp.height, t0 = 0, t1 = comp.duration;
        var adj = comp.layers.addSolid([1, 1, 1], "CAM_MOVE", w, h, 1, comp.duration);
        adj.adjustmentLayer = true;
        adj.moveToBeginning();
        adj.label = 9;

        var fx = adj.property("ADBE Effect Parade").addProperty("ADBE Geometry2");
        var sc = getProp(fx, ["Scale", "ADBE Geometry2-0006"]);
        var po = getProp(fx, ["Position", "ADBE Geometry2-0004"]);
        if (!sc || !po) { return "thiếu thuộc tính Transform"; }

        var m = moveVector(pickMove(), w, h);
        var cx = w / 2, cy = h / 2;

        sc.setValueAtTime(t0, [100, 100]);
        sc.setValueAtTime(t1, [m.s * 100, m.s * 100]);
        po.setValueAtTime(t0, [cx, cy]);
        po.setValueAtTime(t1, [cx + m.dx, cy + m.dy]);
        easeKeys(sc, 2);
        easeKeys(po, 2);
        return null;
    }

    // ------------------------------------------------- chế độ PARALLAX
    function applyParallax(comp) {
        var w = comp.width, h = comp.height, t0 = 0, t1 = comp.duration;
        var n = comp.numLayers;
        if (n < 2) { return "comp chỉ có 1 lớp, không parallax được"; }

        var m = moveVector(pickMove(), w, h);
        var i, depth, k, lay, sc, po, base, s0, s1;

        for (i = 1; i <= n; i++) {
            lay = comp.layer(i);
            if (lay.nullLayer || lay.adjustmentLayer) { continue; }

            // layer 1 = trên cùng = gần camera nhất
            depth = (n === 1) ? 1 : (n - i) / (n - 1);          // 1 = xa, 0 = gần
            k = CFG.parallaxNear + (CFG.parallaxFar - CFG.parallaxNear) * depth;

            sc = lay.property("ADBE Transform Group").property("ADBE Scale");
            po = lay.property("ADBE Transform Group").property("ADBE Position");
            if (!sc || !po) { continue; }

            base = sc.value;
            s0 = [base[0], base[1]];
            s1 = [base[0] * (1 + (m.s - 1) * k), base[1] * (1 + (m.s - 1) * k)];

            sc.setValueAtTime(t0, s0);
            sc.setValueAtTime(t1, s1);

            var pb = po.value;
            po.setValueAtTime(t0, [pb[0], pb[1]]);
            po.setValueAtTime(t1, [pb[0] + m.dx * k, pb[1] + m.dy * k]);

            easeKeys(sc, 2);
            easeKeys(po, 2);
        }
        return null;
    }

    // ------------------------------------------------------------ giao diện
    function run(mode) {
        var sel = app.project.selection, comps = [], i;
        for (i = 0; i < sel.length; i++) {
            if (sel[i] instanceof CompItem) { comps.push(sel[i]); }
        }
        if (comps.length === 0) {
            alert("Chưa chọn comp nào.\nHãy chọn một hoặc nhiều comp ở panel Project rồi chạy lại.");
            return;
        }

        app.beginUndoGroup("Gán chuyển động camera (" + comps.length + " comp)");
        var done = 0, skipped = [];
        for (i = 0; i < comps.length; i++) {
            var err = null;
            try {
                err = (mode === "parallax") ? applyParallax(comps[i]) : applyFlat(comps[i]);
            } catch (e) {
                err = e.toString();
            }
            if (err) { skipped.push(comps[i].name + " — " + err); } else { done++; }
        }
        app.endUndoGroup();

        var msg = "Đã gán chuyển động cho " + done + "/" + comps.length + " comp.";
        if (skipped.length) { msg += "\n\nBỏ qua:\n" + skipped.join("\n"); }
        alert(msg);
    }

    var win = new Window("palette", "Camera auto — Dự án DOM", undefined);
    win.orientation = "column";
    win.alignChildren = ["fill", "top"];
    win.spacing = 10;
    win.margins = 16;

    var info = win.add("statictext", undefined,
        "Chọn comp ở panel Project, rồi chọn chế độ bên dưới.", { multiline: true });
    info.preferredSize = [280, 32];

    var grp = win.add("panel", undefined, "Chế độ");
    grp.orientation = "column";
    grp.alignChildren = ["left", "top"];
    grp.margins = 12;
    var rFlat = grp.add("radiobutton", undefined, "Phẳng — 1 adjustment layer cho cả shot");
    var rPara = grp.add("radiobutton", undefined, "Parallax — animate từng lớp theo độ sâu");
    rFlat.value = true;

    var btn = win.add("button", undefined, "Gán chuyển động");
    btn.onClick = function () { run(rPara.value ? "parallax" : "flat"); };

    win.add("statictext", undefined, "Zoom 3–9% · Pan 1.5–4% · luôn ease in-out");

    win.show();
})();
