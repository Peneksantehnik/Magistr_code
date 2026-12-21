/*
Урок 43. Маркер маршрута, размеры в миллиметрах.
Изменяй параметры, затем F6 для пересчёта. Печать не нужна.
Сквозное отверстие направлено вдоль Y, вне стойки.
*/
base_size = [30, 20, 3];
post_size = [4, 4, 20];
sign_size = [18, 2, 9];
hole_d = 3;
hole_pos_x = 5;
hole_pos_z = 19;
$fn = 72;

assert(abs(hole_pos_x) - hole_d/2 > post_size[0]/2,
       "Отверстие не должно пересекать стойку");
assert(abs(hole_pos_x) + hole_d/2 < sign_size[0]/2,
       "Отверстие не должно выходить сбоку");
assert(hole_pos_z - hole_d/2 > base_size[2]+post_size[2]-sign_size[2]
    && hole_pos_z + hole_d/2 < base_size[2]+post_size[2],
       "Отверстие не должно выходить сверху или снизу");

module board() {
    difference() {
        translate([-sign_size[0]/2, -post_size[1]/2-sign_size[1],
                   base_size[2]+post_size[2]-sign_size[2]])
            cube(sign_size);
        translate([hole_pos_x, -post_size[1]/2+.2, hole_pos_z])
            rotate([90,0,0]) cylinder(h=sign_size[1]+.4,d=hole_d);
    }
}
union() {
    translate([-base_size[0]/2,-base_size[1]/2,0]) cube(base_size);
    translate([-post_size[0]/2,-post_size[1]/2,base_size[2]]) cube(post_size);
    board();
}
