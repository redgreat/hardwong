// ============================================================
// gnsswong 防水外壳 v3 - 参数化设计
// 板: 2650x2100mil = 67.31 x 53.34mm, 双面贴装
//
// 架构: 深底壳 + 平顶盖
//   L2 面(按键/LED/USB/天线)朝上 = 用户面
//   L1 面(模块+电池)朝下, 倒挂于底壳
//
// z 链(底壳外底面=0):
//   floor → 泡棉/电池/间隙/模块 → PCB → L2元件 → 密封沿口 → 顶盖
//
// v3 修正:
//   - z 参考链全部重写, USB-C 开口对齐连接器实际高度
//   - 壁厚 2.6mm, 密封槽 1.4w x 1.1d 留 0.6 槽帮, 可打印
//   - 螺柱在密封圈内侧(原型妥协), 顶盖螺钉孔加 O 圈沉孔密封
//   - 顶盖内侧加压板肋固定 PCB(板无安装孔)
//   - 膜片沉槽带定位, 凸点高度参数化
// ============================================================

part = "assembly";   // bottom | top | membrane | assembly | section | explode

// ---- 板 ----
bd_x  = 67.31;
bd_y  = 53.34;
bd_t  = 1.2;

// ---- 高度链 ----
bat_t     = 8.0;   // 805060 电池
bat_foam  = 1.0;   // 电池底泡棉(压缩后)
mod_h     = 3.4;   // L1 模块屏蔽罩高
mod_gap   = 0.4;   // 模块底与电池间(导热垫/泡棉)
l2_comp_h = 6.0;   // L2 元件最大高(含 patch 天线, 待实测校准)
l2_clear  = 0.6;   // L2 元件顶到顶盖内皮间隙

// ---- 壳体 ----
wall     = 2.6;    // 侧壁(密封槽需要宽度)
floor_t  = 1.6;
lid_t    = 2.0;
groove_w = 1.4;    // 密封槽宽(1.5 硅胶圆条压缩入)
groove_d = 1.1;    // 密封槽深
screw_d  = 2.0;    // M2 自攻
post_d   = 5.0;
bd_clear = 0.35;
led_w    = 1.5;    // PCB 支撑沿宽

// ---- 板坐标(mm, 板西北角原点, x东 y南) ----
usb_pos = [6.35, 40.77];
usb_w   = 9.2;
usb_h   = 3.4;
sw_x    = [10.67, 18.29, 25.91];
sw_y    = 50.29;
led_x   = [35.56, 41.91, 48.26, 54.61];
led_y   = 50.29;

// ---- 派生尺寸 ----
cav_x = bd_x + 2*bd_clear;
cav_y = bd_y + 2*bd_clear;
out_x = cav_x + 2*wall;
out_y = cav_y + 2*wall;

// z 参考(底壳外底=0):
z_pcb_bot = floor_t + bat_foam + bat_t + mod_gap + mod_h;  // PCB 下沿
z_pcb_top = z_pcb_bot + bd_t;                              // PCB 上沿(L2)
z_l2top   = z_pcb_top + l2_comp_h;                         // L2 元件顶
z_rim     = z_l2top + l2_clear;                            // 沿口顶面(密封面)
z_total   = z_rim + lid_t;                                 // 整机高(不含膜凸)

echo(str("整机外尺寸: ", out_x, " x ", out_y, " x ", z_total+0.3, " mm"));

module rr2d(x, y, r) {
  hull() {
    translate([r, r]) circle(r=r, $fn=40);
    translate([x-r, r]) circle(r=r, $fn=40);
    translate([r, y-r]) circle(r=r, $fn=40);
    translate([x-r, y-r]) circle(r=r, $fn=40);
  }
}
module rr3d(x, y, r, h) { linear_extrude(h) rr2d(x, y, r); }

// 圆角矩形环(密封槽用): 外 rr 减内 rr
module rr_ring(x, y, r, w, h) {
  difference() {
    rr3d(x, y, r, h);
    translate([w, w, -0.1]) rr3d(x-2*w, y-2*w, max(r-w, 0.5), h+0.2);
  }
}

// ================= 底壳 =================
module bottom_shell() {
  difference() {
    union() {
      // 主体(整高到沿口)
      rr3d(out_x, out_y, 5, z_rim);
      // 四角挂壁螺柱: 泪滴形贴角加料, 仅存在于板面上方沿口区
      // (z_pcb_top+0.5 起), 不侵入板平面; 咬合材料比圆柱翻倍
      zb0 = z_pcb_top + 0.5;
      for (sx=[0,1], sy=[0,1]) {
        px = sx==0 ? wall+post_d/2+0.4 : out_x-wall-post_d/2-0.4;
        py = sy==0 ? wall+post_d/2+0.4 : out_y-wall-post_d/2-0.4;
        // 泪滴: 柱心圆 + 向角外壁方向的楔形填角(hull 到角壁两点)
        dx = sx==0 ? -1 : 1;
        dy = sy==0 ? -1 : 1;
        translate([0, 0, zb0])
          linear_extrude(z_rim-zb0)
            hull() {
              translate([px, py]) circle(d=post_d, $fn=32);
              translate([px+dx*2.6, py]) circle(d=2.5, $fn=16);
              translate([px, py+dy*2.6]) circle(d=2.5, $fn=16);
              translate([px+dx*2.2, py+dy*2.2]) circle(d=2.0, $fn=16);
            }
      }
    }
    // 内腔(从沿口向下挖, 留地板)
    translate([wall, wall, floor_t])
      rr3d(cav_x, cav_y, 3.5, z_rim);
    // PCB 支撑沿保留: 重填 z_pcb_bot 以下 led_w 宽的环
    //  (差集顺序: 先全挖, 再把支撑环加回来——用单独 feature 实现)
    // 密封槽: 沿口顶面, 居中于壁厚
    go = wall/2 - groove_w/2;   // 槽外缘距外壁
    translate([go, go, z_rim-groove_d])
      rr_ring(out_x-2*go, out_y-2*go, 5-go, groove_w, groove_d+0.2);
    // USB-C 开口: 西壁; 连接器在 PCB 上沿向上 usb_h
    // 开口中心 z = z_pcb_top + usb_h/2, 开孔留 0.6 余量
    uzc = z_pcb_top + usb_h/2;
    translate([-0.1, wall+bd_clear+usb_pos.y-usb_w/2-0.6, uzc-usb_h/2-0.6])
      cube([wall+0.3, usb_w+1.2, usb_h+1.2]);
    // USB 防水塞埋头(外扩锥台简化为矩形凹台)
    translate([-0.1, wall+bd_clear+usb_pos.y-(usb_w+6)/2, uzc-(usb_h+5)/2])
      cube([1.4, usb_w+6, usb_h+5]);
    // ---- 美观: 侧壁双装饰细线(底壳中下部, 凹 0.45 深) ----
    for (gz=[floor_t+4.5, floor_t+6.3])
      translate([-0.15, -0.15, gz])
        rr_ring(out_x+0.3, out_y+0.3, 5.15, 0.6, 0.55);
    // 底部凹刻署名
    translate([out_x/2, out_y/2, 0])
      rotate([180, 0, 0])
        translate([0, 0, 0.42])
          linear_extrude(0.5)
            text("wangcw 2026 v1.1", size=4.5, font="Arial:style=Bold", halign="center", valign="center", $fn=32);
    // 自攻底孔(M2 自攻底孔 1.6, 深入挂壁柱)
    for (px=[wall+post_d/2+0.4, out_x-wall-post_d/2-0.4])
      for (py=[wall+post_d/2+0.4, out_y-wall-post_d/2-0.4])
        translate([px, py, z_rim-8.5])
          cylinder(d=1.6, h=8.6, $fn=20);
  }
  // PCB 支撑沿(腔内壁一圈, z_pcb_bot 往下 1.2 高)
  difference() {
    translate([wall, wall, z_pcb_bot-1.2])
      rr3d(cav_x, cav_y, 3.5, 1.2);
    translate([wall+led_w, wall+led_w, z_pcb_bot-1.3])
      rr3d(cav_x-2*led_w, cav_y-2*led_w, 2.5, 1.4);
  }
  // 电池限位筋(四角矮块)
  bat_x = 60; bat_y = 50;
  bx = wall + bd_clear + (bd_x-bat_x)/2;
  by = wall + bd_clear + (bd_y-bat_y)/2 - 1;
  for (px=[bx-0.8, bx+bat_x-1.2])
    for (py=[by-0.8, by+bat_y-1.2])
      translate([px, py, floor_t]) cube([2, 2, bat_foam+bat_t+0.3]);
}

// ================= 顶盖 =================
module top_shell() {
  difference() {
    // 盖板(坐于沿口顶面)
    rr3d(out_x, out_y, 5, lid_t);
    // ---- 按键膜沉槽(顶面, 南缘条带) ----
    mem_x0 = wall + bd_clear + 6;
    mem_y0 = wall + bd_clear + 42.5;
    translate([mem_x0, mem_y0, lid_t-0.75])
      cube([55, 11, 0.76]);
    // 按键通孔(膜片凸点穿过压开关)
    for (x = sw_x)
      translate([wall+bd_clear+x, wall+bd_clear+sw_y, -0.1])
        cylinder(d=5.4, h=lid_t+0.2, $fn=28);
    // LED 透光孔
    for (x = led_x)
      translate([wall+bd_clear+x, wall+bd_clear+led_y, -0.1])
        cylinder(d=2.6, h=lid_t+0.2, $fn=20);
    // 螺钉过孔 + O 圈/垫圈沉孔(d4.4 深 1.1, 配 M2 螺丝+2.5mm O圈)
    for (px=[wall+post_d/2+0.4, out_x-wall-post_d/2-0.4])
      for (py=[wall+post_d/2+0.4, out_y-wall-post_d/2-0.4]) {
        translate([px, py, -0.1]) cylinder(d=screw_d+0.4, h=lid_t+0.2, $fn=20);
        translate([px, py, lid_t-1.35]) cylinder(d=4.4, h=1.37, $fn=24);
      }
    // ---- 美观: 凹刻品牌字 + 定位图标(顶面北中区, 避开膜片带) ----
    tx = out_x/2 + 4;
    ty = wall + bd_clear + 16;
    translate([tx, ty, lid_t-0.5])
      linear_extrude(0.55)
        text("gnsswong", size=7.5, font="Arial:style=Bold", halign="center", valign="center", $fn=32);
    // 定位 pin 图标(圆+菱形, 文字左侧)
    translate([tx-30, ty, lid_t-0.5])
      linear_extrude(0.55)
        union() {
          circle(r=2.5, $fn=32);
          translate([0, -3.6]) rotate(45) square(3.2, center=true);
        }
  }
  // 压板肋: 顶盖内侧, 闭合后压在 PCB 上沿四周(避开元件区, 仅四边 1mm 条带)
  // 肋高 = z_rim 到 z_pcb_top 间隙减 0.15 压量
  press_h = l2_comp_h + l2_clear - 0.15;
  if (press_h > 0.5)
    difference() {
      translate([wall+0.3, wall+0.3, -press_h])
        rr3d(cav_x-0.6, cav_y-0.6, 3, press_h);
      translate([wall+1.6, wall+1.6, -press_h-0.1])
        rr3d(cav_x-3.2, cav_y-3.2, 2, press_h+0.2);
      // 避让: 南缘(按键/LED/USB 元件带) + 北缘(patch 天线悬伸区) 整条不压
      // 保留东/西侧中段压板
      translate([wall-0.5, wall+bd_clear+38, -press_h-0.1])
        cube([cav_x+1, cav_y, press_h+0.2]);      // 南带
      translate([wall-0.5, wall-0.5, -press_h-0.1])
        cube([cav_x+1, bd_clear+16, press_h+0.2]); // 北带(天线悬伸~12mm+余量)
      // 西南角 USB 连接器区避让
      translate([wall-0.5, wall+bd_clear+30, -press_h-0.1])
        cube([12, 16, press_h+0.2]);
    }
}

// ================= 硅胶膜(TPU 打印) =================
mem_x0 = wall + bd_clear + 6;
mem_y0 = wall + bd_clear + 42.5;
plunger_h = 1.7;   // 凸点高(顶盖皮厚-膜槽深+行程量, 实测校准)
module membrane() {
  difference() {
    union() {
      translate([mem_x0+0.25, mem_y0+0.25, 0]) cube([54.5, 10.5, 1.0]);
      for (x = sw_x)
        translate([wall+bd_clear+x, wall+bd_clear+sw_y, -plunger_h])
          cylinder(d=4.9, h=plunger_h, $fn=28);
    }
    for (x = led_x)
      translate([wall+bd_clear+x, wall+bd_clear+led_y, -0.2])
        cylinder(d=2.2, h=1.5, $fn=20);
  }
}

// ================= 装配 =================
module assembly(expl=0) {
  color("Gainsboro") bottom_shell();
  translate([0, 0, z_rim + expl])
    color("CornflowerBlue", 0.9) top_shell();
  // PCB
  translate([wall+bd_clear, wall+bd_clear, z_pcb_bot])
    color("DarkGreen") linear_extrude(bd_t) rr2d(bd_x, bd_y, 2);
  // 电池
  translate([wall+bd_clear+(bd_x-60)/2, wall+bd_clear+(bd_y-50)/2-1, floor_t+bat_foam])
    color("Silver", 0.85) cube([60, 50, bat_t]);
  // 膜片
  if (expl > 0)
    translate([0, 0, z_rim + expl*1.7 + lid_t - 0.75 + 0.75])
      color("OrangeRed", 0.9) membrane();
}

module section() {
  difference() {
    assembly();
    translate([-2, -2, -2]) cube([out_x+4, out_y/2+2, 60]);
  }
}

module centered(p) {
  translate([-out_x/2, -out_y/2, 0])
    if (p == "bottom") bottom_shell();
    else if (p == "top") top_shell();
    else if (p == "membrane") membrane();
    else if (p == "section") section();
    else if (p == "explode") assembly(10);
    else assembly();
}

centered(part);
