 // Candidate packaging only. X toward chin, Y toward left, Z toward display.
part="assembly"; $fn=48;
module slab(x,y,z,l,w,h,r){translate([x+r,y+r,z])linear_extrude(h)offset(r) square([l-2*r,w-2*r]);}
module body(z,h,i=0){slab(1+i,-9+i,z,140-2*i,78-2*i,h,10-i);}
module seal(z,h){difference(){body(z,h,1);body(z-.1,h+.2,2.4);}}
module sma(){translate([-2,18,8])rotate([0,90,0])cylinder(d=7,h=10);}
module usb(){translate([27,63,3])cube([12.8,9,6]);}
module front(){
 difference(){
 body(1,21);
 body(0,20,3);
 slab(24.6,12,19,53.6,36,5,1);
 slab(22,9.5,21.4,59,41,.9,2);
 slab(82,3,21.4,38,54,1,4);
 for(q=keys)translate([q[0],q[1],19])cylinder(d=8,h=5);
 sma();usb();
 for(q=sides)translate([q[0]-4,q[1]-3,5])cube([8,6,5]);
 }
}
module rear(){difference(){body(-13.5,14.5);body(-11.5,14,3);seal(.25,1);}}
module plug(){union(){translate([27.1,65,3.1])cube([12.6,4.2,5.8]);translate([25,69,2])cube([16.8,1.2,8]);}}
keys=[[89,49],[89,30],[89,11],[101,43],[101,30],[101,17],[113,30]];
sides=[[92,-7],[106,-7],[91,67]];
module face(){
 color("#1c3139")front();
 color("#527261")slab(22.1,9.6,21.45,58.8,40.8,.95,2);
 color("#bad397")slab(25.43,12.69,22.4,51.94,34.62,.03,1);
 color("#243c48")slab(82.1,3.1,21.45,37.8,53.8,.95,4);
 for(q=keys)color(q==[101,30]?"#ff983a":"#557381")translate([q[0],q[1],22.4])cylinder(d=10,h=1.6);
 for(q=sides)color("#e78f38")translate([q[0]-4,q[1]-3,5])cube([8,6,5]);
 color("#536879")plug();
}
module fit(){
 color("#29765e")slab(8,-5.1,7.5,100,70.2,1.615,3);
 color("#bcc8cf")translate([46,2.5,-10.5])cube([65,55,9.5]);
 color([1,.5,0,.3])translate([46,2.5,-1])cube([65,55,2]);
 color("gold")translate([10,.5,-10.5])cube([28,59,.2]);
 color("salmon")translate([124,4,5])cube([12,52,4]);
 color("#686e73")translate([21.4,1.75,13.63])cube([60,49.5,5.6]);
 color("black")translate([39.8,58.65,9.115])cube([23.2,5.25,1.9]);
 color("orange")translate([41.9,51.25,10.35])cube([19,8.1,.3]);
 color("orange")translate([41.9,51.25,10.35])cube([19,2.4,3.28]);color("silver")translate([41,24,3.4])cube([5,9,4]);
}
if(part=="front")front();
if(part=="rear")rear();
if(part=="plug")plug();
if(part=="seal")seal(.25,.95);
if(part=="fit")fit();
if(part=="assembly"){face();color("#293d47")rear();color("gold")translate([-4.14,18,8])rotate([0,90,0])cylinder(d=6.2,h=6);}
