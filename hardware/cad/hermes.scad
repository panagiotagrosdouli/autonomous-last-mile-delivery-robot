// Hermes conceptual assembly, millimetres. NOT a fabrication drawing.
// Parametric geometry aligned with the nominal URDF. No structural certification.
$fn=48;
length=650; width=420; height=220;
wheel_r=120; wheel_w=60; track=500;
cargo_l=500; cargo_w=380; cargo_h=220;
wall=4; clearance=120;
module centered_box(s) { cube(s,center=true); }
module shell(s,t) {
    difference() {
        centered_box(s);
        translate([0,0,t]) centered_box([s[0]-2*t,s[1]-2*t,s[2]]);
    }
}
module wheel(y) {
    translate([0,y,wheel_r]) rotate([90,0,0]) {
        color("black") cylinder(h=wheel_w,r=wheel_r,center=true);
        color("silver") cylinder(h=wheel_w+1,r=wheel_r*.6,center=true);
    }
}
module caster(x) { translate([x,0,40]) color("gray") sphere(40); }
module deck() {
    color("steelblue") translate([0,0,2*wheel_r]) shell([length,width,height],wall);
    color("lightgray") translate([0,0,2*wheel_r+height]) shell([cargo_l,cargo_w,cargo_h],wall);
    color("steelblue") translate([0,0,2*wheel_r+height+cargo_h/2+wall]) centered_box([cargo_l,cargo_w,wall]);
}
module sensors() {
    color("black") translate([220,0,2*wheel_r+360]) cylinder(h=50,r=40,center=true);
    color("dimgray") translate([320,0,2*wheel_r+290]) centered_box([50,80,40]);
    color("red") translate([-240,0,2*wheel_r+height+cargo_h/2+20]) cylinder(h=25,r=25,center=true);
}
deck(); wheel(track/2); wheel(-track/2); caster(240); caster(-240); sensors();
