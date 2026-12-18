// Turing Machine V6.1   |   two-pair reader   |   A   |   mm
// F6 then export the individual parts at 100%. Use supports.
// part = 0 is the +X side, 1 is -X. 2 shows the installed pair.
// The CAD axes are Studio X, Studio Z and height above the 40490 top.
// For the Studio origin translate in Y by +7.2 mm after turning up.
part = 2;
$fn=48;
pivot = 15.2;             // height above 40490 top
land = 21.28;             // root seat, includes adhesive allowance
bore = 3.40;
head = 6.60;              // maximum mouth for 90 degree flush screw
foot = 2.4;
wire = 2.2;
span = 16;                // contact centre to root
pitch = 3.0;
root = span+pitch/2;
relief = 22.35;
eps = 0.02;
module block(x1,x2,z1,z2,h1,h2) {
    translate([x1,z1,h1]) cube([x2-x1,z2-z1,h2-h1]);
}
module support() {
    difference() {
        union() {
            // Straddle the carriage on the +Z side of the write post.
            block(12,23,-12,36,0,foot);
            block(22,36,15,26,0,foot);
            block(30,36,15,26,0,pivot+2.2);
            block(25,36,15,25,pivot-2.2,pivot+2.2);
            block(relief,26.4,-25,25,pivot-2.2,pivot+2.2);
            for (s=[0,1]) mirror([0,s,0])
                block(land,relief+.1,root,25,pivot-1.65,pivot+1.65);
        }
        // Flush 90 degree seats. Bed is at 0. Positive Z is up in CAD.
        for (z=[-8,32]) translate([16,z,0]) {
            translate([0,0,-eps]) cylinder(d=bore,h=foot+eps*2);
            translate([0,0,foot-(head-bore)/2])
                cylinder(d1=bore,d2=head+2*eps,h=(head-bore)/2+eps);
        }
        for (z=[-22.5,22.5]) translate([19,z,pivot])
            rotate([0,90,0]) cylinder(d=wire,h=19);
    }
}
if(part==0 || part==2) support();
if(part==1 || part==2) mirror([1,0,0]) support();
