// HERMES provisional mechanical envelope, mm. NOT fabrication-ready.
// Real mounting holes, material, fasteners, and structural ratings are TBD.
// Export individual parts using -D 'part="deck"' (or cargo, lid, axle_envelope).
$fn=64;
part="assembly";
L=650; W=420; track=500; wheel_r=120; wheel_w=60;
deck_z=150; deck_t=6; cargo_l=500; cargo_w=380; cargo_h=220; wall=4;
cargo_z=deck_z+deck_t+80; caster_x=240; caster_r=40;
assert(W/2 < track/2-wheel_w/2, "wheel clearance violated");
assert(cargo_l<L && cargo_w<W && wall>0 && cargo_h>2*wall);
module deck(){ translate([-L/2,-W/2,deck_z]) cube([L,W,deck_t]); }
module cargo(){ translate([-cargo_l/2,-cargo_w/2,cargo_z]) difference(){
    cube([cargo_l,cargo_w,cargo_h]);
    translate([wall,wall,wall]) cube([cargo_l-2*wall,cargo_w-2*wall,cargo_h]);
}}
module lid(){ translate([-cargo_l/2,-cargo_w/2,cargo_z+cargo_h]) cube([cargo_l,cargo_w,wall]); }
module axle_envelope(){ translate([0,0,wheel_r]) rotate([90,0,0]) cylinder(h=track+wheel_w,r=12,center=true); }
module wheels(){ for(y=[-track/2,track/2]) translate([0,y,wheel_r]) rotate([90,0,0]) cylinder(h=wheel_w,r=wheel_r,center=true); }
module caster_envelopes(){ for(x=[-caster_x,caster_x]) translate([x,0,caster_r]) sphere(r=caster_r); }
module support_envelopes(){
  for(x=[-caster_x,caster_x]) translate([x-25,-25,2*caster_r]) cube([50,50,deck_z-2*caster_r]);
  for(y=[-W/2+15,W/2-15]) translate([-30,y-15,wheel_r]) cube([60,30,deck_z-wheel_r]);
  for(x=[-cargo_l/2+30,cargo_l/2-30]) for(y=[-cargo_w/2+30,cargo_w/2-30])
    translate([x-15,y-15,deck_z+deck_t]) cube([30,30,cargo_z-deck_z-deck_t]);
}
module sensor_envelopes(){
  translate([200,0,cargo_z+cargo_h+wall]) cylinder(h=50,r=40);
  translate([cargo_l/2,-40,cargo_z+cargo_h-60]) cube([50,80,40]);
}
if(part=="deck") deck();
else if(part=="cargo") cargo();
else if(part=="lid") lid();
else if(part=="axle_envelope") axle_envelope();
else if(part=="assembly") {
  color("steelblue") deck(); color("gainsboro") cargo(); color("steelblue") lid();
  color("dimgray") axle_envelope(); color("black") wheels(); color("gray") caster_envelopes();
  color("silver") support_envelopes(); color("darkslategray") sensor_envelopes();
} else assert(false,"Unknown part");
