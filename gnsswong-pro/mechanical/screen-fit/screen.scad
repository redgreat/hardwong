// Mechanical study only. No enclosure or switch. Units mm.
x=61.5; // [30:0.5:112]
y=18; // [4:0.5:22]
gap=0; // [0:1:35]
module b(pos,size,c){color(c)translate(pos) cube(size);}
mirror([0,1,0]){
 b([8,6,7.5],[100,58,1.615],"SeaGreen");
 b([37,6,9.12],[52,11,.1],"Tomato");
 b([89,6,9.12],[19,10.05,.1],"Tomato");
 b([96.94,34,9.115],[5.25,23.2,1.9],"DarkSlateGray");
 b([72.05,36.2,9.115],[19.9,23.6,2.4],"Silver");
 b([43,18,-10.5-gap],[65,55,9.5],"Gray");
 b([43,18,-1-gap],[65,55,2],[1,.6,.2,.3]);
 b([5,19,15.7+gap],[50,50,17.3],"Wheat");
 b([x,y,14.4+gap],[49.5,60,5.6],"DarkSlateGray");
 b([x+3.94,y+4.03,20+gap],[34.62,51.94,.01],"YellowGreen");
 b([x-12.5,y+20.5,14.4+gap],[12.5,19,.3],"Orange");
}
