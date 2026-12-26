// GNSSWong Pro R0.9 fit prototype. Dimensions in mm.
// Drawing coords X, Y down, Z toward front. Exported coords X,-Y,Z.
$fn=36;
part="preview"; // [preview,base,lid,deck,boot,stem,stopper,lens,seal]
show_internals=true;
cover_lift=0; // [0:1:60]
W=174; H=85.5; waist=71.5; split=12.2; wall=4.5; R=8; eps=.02;
cord=1.5; squeeze=.22; groove=2.15; depth=cord*(1-squeeze);
keys=[for(i=[0:5])43.8+11.5*i];
mounts=[[10.3,8.3],[105.7,8.3],[26.425,61.1],[105.8,54.45]];
// Rear access M2. Heads sit on individual sealing washers.
screws=[[5.75,10],[53,3.55],[99,3.55],[133,3.55],[164,3.55],
        [5.75,57],[49.55,66.3],[95.55,66.3],[115,80.55],[163,80.55]];
function shortBoss(p)=p.y==57 || p.x==49.55;
module block(x,y,z,a,b,c) {translate([x,y,z])cube([a,b,c]);}
module roundbox(x,y,z,a,b,h,r){
 translate([x,y,z])linear_extrude(height=h)
 hull()for(i=[r,a-r],j=[r,b-r])translate([i,j])circle(r=r);
}
// Contoured hand grip. The flared end carries the battery and display.
module outline(d){
 offset(delta=-d)offset(r=7.2)offset(delta=-7.2)
 polygon([[0,-2],[W,-2],[W,H],[105.9,H],[105.9,waist],[0,waist]]);
}
module shellShape(d,z,h){translate([0,0,z])linear_extrude(height=h)outline(d);}
module gasket(z,h,w){
 difference(){shellShape(2.25-w/2,z,h);shellShape(2.25+w/2,z-eps,h+2*eps);}
}
module boss(p,z,h){
 translate([p.x,p.y,z])cylinder(r=2.18,h=h);
}
module gripCuts(){
 // Blind scallops on opposite edge, stop above the seal.
 for(x=[18:7:90]) hull(){
   for(z=[17.6,28.6])translate([x+(z-17.6)*.28,-3.2,z])sphere(r=1.95,$fn=12);
 }
}
module boreY(x,y,z,d,h){translate([x,y,z]) rotate([-90,0,0])cylinder(d=d,h=h);}
module boreX(x,y,z,d,h){translate([x,y,z]) rotate([0,90,0])cylinder(d=d,h=h);}
module base(){
 difference(){
  union(){
   difference(){
    shellShape(0,0,split);
    shellShape(wall,2.1,split);
   }
   // integral battery pan with a flat print bed and a perimeter lead-in
   roundbox(108.6,8,-5.6,61.5,72.4,7.7,3);
   for(p=mounts)translate([p.x,p.y,2])cylinder(d=3.6,h=5.5);
   for(p=screws)boss(p,0,split);
   block(109,6,2,60,2.9,7.05);block(111.1,78,2,57.9,2.9,7.05);
   // Compact straight USB entry. Key stems run in the wall itself.
   for(x=[24.6,40.5])block(x,65,2,1.5,3,8.7);
   block(25,65,10,16.5,3,1);
  }
  roundbox(110.8,10.2,-3.4,57.1,68,6,1.2);
  gasket(split-depth,depth+eps,groove);
  for(p=screws){
    translate([p.x,p.y,-1])cylinder(d=2.24,h=split+2);
    translate([p.x,p.y,-6])cylinder(d=4.3,h=8.25);
  }
  for(p=mounts)translate([p.x,p.y,3])cylinder(d=1.12,h=5);
  boreX(-1,18,7.035,7.0,7);
  block(27.2,64.5,2,12.4,11,7.7);
  for(x=keys)boreY(x,66,6.7,3.25,21);
  for(x=keys)boreY(x,70.14,6.7,5.95,3);
  // flat adhesive seat for a one-piece flexible boot
  block(39.9,waist-.45,2.45,65.4,1,8.5);
 }
}
// The cable keeps its old route above the shorter control wall.
module hood(d,z,h){
 roundbox(d,5+d,z,60-2*d,77.9-2*d,h,8-d);
}
module roof(d,inside=false){
 intersection(){
  union(){
   shellShape(d,split-(inside?1:0),26);
   hood(d,split+(inside?.85:0),26);
  }
  translate([0,H+1,0])rotate([90,0,0])linear_extrude(height=H+6)
   polygon(inside ? [[0,11],[W,11],[W,17.6],[106.6,17.6],[93.6,34],[0,34]]
                  : [[0,split],[W,split],[W,20.4],[108,20.4],[95,36.4],[0,36.4]]);
 }
}
module lid(){
 difference(){
  union(){
   difference(){
    roof(0);
    roof(wall,true);
   }
   for(p=screws)boss(p,split,shortBoss(p)?3.25:6.9);
   // GNSS side guides; cable exit at low X, high Y is open.
   for(x=[14,40])block(x,17,19.8,10,1.6,14.4);
   block(55.45,24,19.8,1.6,38,14.4);
   block(22,69.45,19.8,24,1.6,14.4);
  }
  for(p=screws)translate([p.x,p.y,split-.1])cylinder(d=1.65,h=shortBoss(p)?2.7:5.6);
  gripCuts();
  // lens pocket and viewing aperture
  roundbox(111.09,15.1,18.9,43.7,61,3,2.2);
  roundbox(113.59,17.6,16.8,38.7,56,5,1);
  // APEM keyed flat, local wall reduced to 3.7
  intersection(){boreY(78,65.5,24.65,13.6,8);block(65,64.5,15,19.1,10,20);}
  boreY(78,66,24.65,20.8,1.8);
 }
}
module deck(){
 difference(){
  roundbox(109,5.5,9.05,59.8,74.3,1.3,4);
  for(p=screws)translate([p.x,p.y,8])cylinder(r=2.55,h=5);
  block(108,66,8,2.8,15,5);
  block(108,35,8,3.5,21,4);
  block(108,19,8,6,5,4);
 }
 for(y=[13.5,76])block(116,y,10.3,41,1.4,1.5);
 for(y=[18,67])block(161.6,y,10.3,1.5,6,1.5);
}
module plunger(i){
 x=keys[i];
 boreY(x,63.55,6.7,1.12,1.35);
 boreY(x,64.85,6.7,2.5,6.35);
 boreY(x,71.1,6.7,5.4,1.05);
}
module boot(){
 difference(){
  block(40.05,71.15,2.6,65.1,.8,8.2);
  for(x=keys)boreY(x,70.5,6.7,6.2,2);
 }
 // Raised index on OK and two bars on Record.
 boreY(keys[2],73.55,6.7,2,.65);
 for(j=[-1,1])block(keys[5]+j-.35,73.55,5.25,.7,.55,2.9);
 for(x=keys)difference(){
  boreY(x,71.15,6.7,3.8*2,2.55);
  boreY(x,70.5,6.7,6.2,1.9);
 }
}
module stopper(){
 roundbox(27.23,67.5,2.03,12.34,4.15,7.64,.45);
 block(26.1,71.5,1,13.7,1.8,10);
}
module lens(){roundbox(111.34,15.35,19.2,43.2,60.5,1.2,2);}
// Preview-only envelopes. F6 and part exports omit the reference components.
module internals(){
 color("#327e60") difference(){
  roundbox(8,6,7.5,100,58,1.615,2);
  for(p=mounts)translate([p.x,p.y,7])cylinder(d=1.6,h=3);
 }
 color("#b8c3cb") block(111.8,12,-3.1,55,65,9.5);
 color("#ec904a",.4) block(111.8,12,6.4,55,65,2);
 color("#203442") block(111.69,15.6,10.35,49.5,60,5.6);
 color("#bacc91") block(115.63,19.63,15.95,34.62,51.94,.02);
 color("#d98523") block(99.19,36.1,10.35,12.5,19,.30);
 color("#4d5760") block(96.94,34,9.115,5.25,23.2,1.9);
 color("#d2b16d") block(5,19,15.7,50,50,17.3);
 color("#273138") boreY(78,51.4,24.65,13.6,27.8);
 color("#808991") boreX(-4.14,18,7.035,6.35,12.14);
}
module allParts(){
 color("#344a58")base();
 translate([0,0,cover_lift])color("#1e363c",.55)lid();
 color("#9bb6c3")deck();
 color("#e78733"){for(i=[0:5])plunger(i);boot();stopper();}
 translate([0,0,cover_lift])color("#b1def2",.4)lens();
 color("orange")gasket(split-depth,depth,1.5);
}
mirror([0,1,0]){
 if(part=="base")base();
 if(part=="lid")lid();
 if(part=="deck")deck();
 if(part=="boot")boot();
 if(part=="stopper")stopper();
 if(part=="lens")lens();
 if(part=="seal")gasket(split-depth,depth,1.5);
 if(part=="stem")plunger(0);
 if(part=="preview"){allParts(); if(show_internals && $preview)internals();}
}



