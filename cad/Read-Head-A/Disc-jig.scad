// V6.1 reader | disc centring nest | mm
// Disc goes face down in the lower recess. The bush enters from above.
// Use non-stick release on the jig only. Keep adhesive off the wall.
// Check diameters and depth with the real bush and disc. Adjust for shrinkage.
disc_bore = 6.12;
bush_bore = 7.34;
disc_depth = .16;   // 0.20 installed stack, 0.04 nominal proud of shoulder
height = 6;
$fn = 96;
difference(){
    cylinder(d=15, h=height);
    translate([0,0,-.1]) cylinder(d=3,h=height+.2);
    translate([0,0,3]) cylinder(d=disc_bore,h=3.1);
    translate([0,0,3+disc_depth]) cylinder(d=bush_bore,h=3);
    translate([0,0,5.5]) cylinder(d1=bush_bore,d2=bush_bore+1.2,h=.6);
}
