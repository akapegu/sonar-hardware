// Sonar silent-speech rig v2: printable glasses with all electronics on board
// Units: mm. Axes: X = across the face (+X = speaker side), Y = toward the ears, Z = up.
// Lens centres sit at Z = 0. Front face of the frame is Y = 0.
//
// part = "assembly"  : everything, with part models shown (preview only)
//        "front"     : front frame with speaker + mic pods      (print front face down)
//        "temple_E"  : electronics temple, mic side             (print inner face down)
//        "temple_P"  : plain temple, speaker side (no housing while USB-powered)
//        "lid_E" / "lid_P" : housing lids
//        "parts"     : just the component models, laid out
part = "assembly";
$fn = 48;

// ---------- fit (measure your own glasses and change these) ----------
lens_w = 50;      // lens opening width
lens_h = 36;      // lens opening height
lens_r = 9;       // lens corner radius
rim    = 5;       // rim width
bridge = 18;      // gap between lenses
ft     = 6;       // frame thickness (front to back)
temple_len = 145; // hinge to tip
ear_y  = 118;     // where the temple bends down over the ear
ear_bend = 25;    // bend angle

// ---------- components (from datasheets; measure your modules) ----------
spk_d = 5.0;  spk_t = 1.48;  spk_back = 2.4;          // UA-C0503-3T
mic_l = 3.50; mic_w = 2.65; mic_h = 0.98;             // SPH0641LU4H-1 (LGA, bottom port)
micpcb_x = 7.0; micpcb_y = 5.5; micpcb_t = 0.8;       // mic board, one mic each (see README)
teensy_l = 61.0; teensy_w = 17.8; teensy_h = 5.5;     // Teensy 4.1 incl. parts both sides
dac_l = 32; dac_w = 19; dac_h = 4.5;                  // PCM5102A module, pins removed  (MEASURE)
drv_l = 30; drv_w = 19; drv_h = 6;                    // op-amp driver board            (MEASURE)
pb_l = 36.2; pb_w = 22.9; pb_h = 6;                   // Adafruit PowerBoost 500C       (MEASURE)
bat_l = 50; bat_w = 20; bat_h = 7;                    // LiPo 702050 (~700 mAh)
sw_l = 8.6; sw_w = 3.6; sw_h = 3.6;                   // mini slide switch

// ---------- derived ----------
tol = 0.3; wall = 1.6;
xc    = bridge/2 + rim + lens_w/2;      // lens centre X
x_out = bridge/2 + 2*rim + lens_w;      // outer edge of rim
z_top = lens_h/2 + rim;
z_bot = -z_top;
tilt  = 15;                              // pods face down and back toward the mouth
pitch = 15;                              // spacing between the two speakers / two mics

// pods
spk_pd = 9;   spk_L = lens_w - 2*lens_r - 2;   // sensor strip built into the lower rim
mic_pd = 9;   mic_L = spk_L;
pod_h  = 3;                                    // lower rim grows only 3 mm down (front edge)

// temples / housings
th_x = 4;  th_z0 = 7; th_z1 = 17;               // temple bar thickness and height range
end_x0 = x_out - 2; end_x1 = x_out + 4;         // end block (temple joint)
hy0 = 30; hy1 = 108; hz0 = -2; hz1 = 25;        // housing span on temple
hx  = 16;                                       // housing depth (outward)
lid_t = 1.6; boss_d = 5; pilot_d = 1.7; clear_d = 2.4;
groove_w = 2.6; groove_d = 2.2;

// ================= helpers =================
module rrect(w, h, r) offset(r) square([w - 2*r, h - 2*r], center = true);
module rbox(l, w, h, r = 1.5) linear_extrude(h) offset(r) square([l - 2*r, w - 2*r], center = true);
// extrude a 2D (x,z) shape along +Y from y0 with thickness t
module xz_extrude(t, y0 = 0) translate([0, y0 + t, 0]) rotate([90, 0, 0]) linear_extrude(t) children();
// extrude a 2D (y,z) shape along +X from x0 with thickness t
module yz_extrude(t, x0 = 0) translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(t) children();
// groove path on the frame's back face through a list of (x,z) points
module groove(pts) for (i = [0:len(pts) - 2]) hull() for (p = [pts[i], pts[i + 1]])
    translate([p[0], ft - groove_d, p[1]]) rotate([-90, 0, 0]) cylinder(d = groove_w, h = groove_d + 1, $fn = 16);

// ================= component models (from datasheet dimensions) =================
module m_speaker() color("silver") difference() {
    cylinder(d = spk_d, h = spk_t);
    translate([0, 0, -0.01]) cylinder(d = spk_back, h = 0.3);          // back opening
    translate([0, 0, spk_t - 0.2]) cylinder(d = 3.0, h = 0.3);         // front port mesh
}
module m_mic_board() {
    color("darkgreen") difference() {
        translate([-micpcb_x/2, -micpcb_y/2, 0]) cube([micpcb_x, micpcb_y, micpcb_t]);
        translate([0, 0, -0.1]) cylinder(d = 0.6, h = 2);              // acoustic port hole
    }
    color("silver") translate([-mic_l/2, -mic_w/2, micpcb_t]) cube([mic_l, mic_w, mic_h]);
}
module m_box(l, w, h, c) color(c) translate([-l/2, -w/2, 0]) cube([l, w, h]);
module m_teensy41() { m_box(teensy_l, teensy_w, 1.6, "green");
    color("silver") translate([teensy_l/2 - 5, -4, 1.6]) cube([5.7, 8, 3]);       // micro-USB
    color("black")  translate([-teensy_l/2 + 1, -6, -1.4]) cube([12, 12, 1.4]); } // microSD (bottom)
module m_dac()     m_box(dac_l, dac_w, dac_h, "purple");
module m_driver()  m_box(drv_l, drv_w, drv_h, "olive");
module m_pboost()  m_box(pb_l, pb_w, pb_h, "royalblue");
module m_battery() m_box(bat_l, bat_w, bat_h, "lightgrey");
module m_switch()  m_box(sw_l, sw_w, sw_h, "black");

// ================= front frame =================
module front2d() {
    for (s = [-1, 1]) translate([s * xc, 0]) difference() {
        rrect(lens_w + 2*rim, lens_h + 2*rim, lens_r + rim);
        rrect(lens_w, lens_h, lens_r);
    }
    translate([0, (10 + z_top) / 2]) square([bridge + 2*rim, z_top - 10], center = true); // bridge
    for (s = [-1, 1]) translate([s * (end_x0 + end_x1) / 2, 11]) square([end_x1 - end_x0, 14], center = true);
}
// pod body: YZ profile with a sloped bottom face (normal points down and back)
module pod_body(L, pd) {
    zf = z_bot - pod_h; zb = zf + pd * tan(tilt);
    translate([-L/2, 0, 0]) yz_extrude(L)
        polygon([[0, z_bot + 3], [pd, z_bot + 3], [pd, zb], [0, zf]]);
}
// place children on the pod's bottom face at local x, local z up into the pod
module on_pod_face(pd, x) {
    zf = z_bot - pod_h;
    translate([x, pd/2, zf + (pd/2) * tan(tilt)]) rotate([tilt, 0, 0]) children();
}
module speaker_pod_cut() {
    for (sx = [-pitch/2, pitch/2]) on_pod_face(spk_pd, sx) {
        translate([0, 0, -0.01]) cylinder(d = spk_d + tol, h = spk_t + 0.4);  // pocket, front port faces out
        cylinder(d = spk_back + 0.6, h = spk_t + 1.2);                                // back vent + wire hole
    }
    // internal cavity behind the speakers, open at the pod's back face (open back volume + wire exit)
    on_pod_face(spk_pd, 0) translate([-(pitch + spk_d)/2, -1.5, spk_t + 0.4]) cube([pitch + spk_d, spk_pd, 1.6]);
}
module mic_pod_cut() {
    for (sx = [-pitch/2, pitch/2]) on_pod_face(mic_pd, sx) {
        translate([-(micpcb_x + tol)/2, -(micpcb_y + tol)/2, -0.01])
            cube([micpcb_x + tol, micpcb_y + tol, micpcb_t + mic_h + 0.8]);   // board flush with face
    }
    on_pod_face(mic_pd, 0) translate([-(pitch + micpcb_x)/2, -micpcb_y/2, micpcb_t + mic_h + 0.6])
        cube([pitch + micpcb_x, mic_pd, 1.6]);                               // wire cavity, open at back
}
module front() {
    difference() {
        union() {
            xz_extrude(ft) front2d();
            // end blocks extend back to take the temples
            for (s = [-1, 1]) translate([s > 0 ? end_x0 : -end_x1, 0, 4]) cube([end_x1 - end_x0, 14, 14]);
            // nose pads
            for (s = [-1, 1]) translate([s * (bridge/2 + 1.5), ft - 0.5, -4])
                rotate([0, s * 20, 0]) translate([-1.5, 0, 0]) cube([3, 9, 12]);
            translate([ xc, 0, 0]) pod_body(spk_L, spk_pd);   // speaker pod (+X side)
            translate([-xc, 0, 0]) pod_body(mic_L, mic_pd);   // mic pod (-X side)
        }
        translate([ xc, 0, 0]) speaker_pod_cut();
        translate([-xc, 0, 0]) mic_pod_cut();
        // lens openings stay clear through the pods' top
        for (s = [-1, 1]) translate([s * xc, -1, 0]) rotate([-90, 0, 0])
            linear_extrude(ft + 20) rrect(lens_w, lens_h, lens_r);
        // wire grooves on the back face: pods -> outer rim -> end block, and across the top
        for (s = [-1, 1]) groove([[s * xc, z_bot + 2.5], [s * (x_out - 3), z_bot + 2.5],
                                  [s * (x_out - 3), 11]]);
        groove([[x_out - 3, z_top - 2.5], [-(x_out - 3), z_top - 2.5]]);
        for (s = [-1, 1]) groove([[s * (x_out - 3), 11], [s * (x_out - 3), z_top - 2.5]]);
        // screw holes through end blocks (along X) for the temples
        for (s = [-1, 1], yy = [4, 10]) translate([s > 0 ? end_x0 - 1 : -end_x1 - 1, yy, 11])
            rotate([0, 90, 0]) cylinder(d = pilot_d, h = end_x1 - end_x0 + 2);
        // wire pass from groove into the temple joint
        for (s = [-1, 1]) translate([s * (x_out - 3), ft - 2, 11]) rotate([-90, 0, 0]) cylinder(d = 3, h = 10);
    }
}

// ================= temples =================
module temple_profile() {   // (y, z)
    union() {
        translate([2, th_z0]) square([ear_y - 2, th_z1 - th_z0]);
        translate([ear_y, th_z0]) rotate(-ear_bend) square([temple_len - ear_y, th_z1 - th_z0]);
        translate([ear_y, (th_z0 + th_z1)/2]) circle(d = th_z1 - th_z0);
    }
}
module housing_shell() {
    translate([0, hy0, hz0]) cube([hx, hy1 - hy0, hz1 - hz0]);
}
module housing_cut() {
    translate([wall, hy0 + wall, hz0 + wall]) cube([hx, hy1 - hy0 - 2*wall, hz1 - hz0 - 2*wall]);
}
module housing_bosses() {
    for (y = [hy0 + wall + boss_d/2, hy1 - wall - boss_d/2], z = [hz0 + wall + boss_d/2, hz1 - wall - boss_d/2])
        translate([0, y, z]) rotate([0, 90, 0]) difference() {
            cylinder(d = boss_d, h = hx);
            translate([0, 0, wall]) cylinder(d = pilot_d, h = hx);
        }
}
// side = +1 for the +X (speaker/power) temple, -1 for the -X (mic/electronics) temple
module temple(side, kind) {
    x_in = end_x1;                      // temple inner face sits against the end block's outer face
    mirror([side < 0 ? 1 : 0, 0, 0]) difference() {
        union() {
            yz_extrude(th_x, x_in) temple_profile();
            if (kind == "E") translate([x_in + th_x, 0, 0]) difference() { housing_shell(); housing_cut(); }
            if (kind == "E") translate([x_in + th_x, 0, 0]) housing_bosses();
            // front tab that overlaps the end block (screwed along X)
            translate([x_in, 0, 4]) cube([th_x, 14, 14]);
        }
        // screw holes into the end block
        for (yy = [4, 10]) translate([x_in - 1, yy, 11]) rotate([0, 90, 0]) cylinder(d = clear_d, h = th_x + 2);
        // wire groove on top of the temple, from the joint to the housing
        translate([x_in + th_x/2 - groove_w/2, -1, th_z1 - groove_d]) cube([groove_w, hy0 + 4, groove_d + 1]);
        translate([x_in + th_x - 0.5, hy0 - 0.5, th_z1 - groove_d - 1]) cube([wall + 2, 5, 4]);  // into housing
        // access holes
        if (kind == "E") {
            translate([x_in + th_x + wall, hy1 - wall - 1, hz0 + wall + 2]) cube([7, wall + 2, 10]);   // Teensy USB
            translate([x_in + th_x + wall, hy0 - 1, hz0 + wall + 2]) cube([4, wall + 2, 14]);          // microSD
        }
    }
}
module lid() difference() {
    translate([0, 0, 0]) cube([hy1 - hy0, hz1 - hz0, lid_t]);
    for (y = [wall + boss_d/2, hy1 - hy0 - wall - boss_d/2], z = [wall + boss_d/2, hz1 - hz0 - wall - boss_d/2])
        translate([y, z, -1]) cylinder(d = clear_d, h = lid_t + 2);
}

// ================= component placement (assembly preview) =================
module placed_parts() {
    // speakers in pods (front ports facing out of the sloped face)
    for (sx = [-pitch/2, pitch/2]) translate([xc, 0, 0]) on_pod_face(spk_pd, sx) translate([0, 0, 0.4]) mirror([0,0,1]) translate([0,0,-spk_t]) m_speaker();
    for (sx = [-pitch/2, pitch/2]) translate([-xc, 0, 0]) on_pod_face(mic_pd, sx) m_mic_board();
    // electronics housing (-X side): Teensy on the bottom layer, DAC + driver above
    xb = -(end_x1 + th_x + wall);
    translate([xb - 1.6, (hy0 + hy1)/2 + 2, (hz0 + hz1)/2]) rotate([0, -90, 0]) rotate([0, 0, 90]) m_teensy41();
    translate([xb - 8.5, hy0 + 4 + dac_l/2, (hz0 + hz1)/2]) rotate([0, -90, 0]) rotate([0, 0, 90]) m_dac();
    translate([xb - 8.5, hy1 - 4 - drv_l/2, (hz0 + hz1)/2]) rotate([0, -90, 0]) rotate([0, 0, 90]) m_driver();
    // USB-powered for now: no battery housing on the +X temple
}

// ================= output =================
if (part == "front")    rotate([90, 0, 0]) front();   // front face down
if (part == "temple_E") rotate([0, -90, 0]) translate([-end_x1, 0, 0]) mirror([1,0,0]) temple(-1, "E");
if (part == "temple_P") rotate([0, -90, 0]) translate([-end_x1, 0, 0]) temple(1, "P");
if (part == "lid_E") lid();
if (part == "parts") {
    m_speaker(); translate([10, 0, 0]) m_mic_board();
    translate([0, 25, 0]) m_teensy41(); translate([0, 50, 0]) m_dac(); translate([40, 50, 0]) m_driver();
    translate([0, 75, 0]) m_pboost(); translate([45, 75, 0]) m_battery(); translate([80, 75, 0]) m_switch();
}
if (part == "assembly") {
    color("dimgray") front();
    color("slategray") temple(1, "P");
    color("slategray") temple(-1, "E");
    placed_parts();
}
