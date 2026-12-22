using System;
var v = new string[4];
for (int i = 0; i < v.Length; i++) v[i] = (Console.ReadLine() ?? "").Trim();
foreach (var value in v) if (value.Length == 0) { Console.WriteLine("Заполни все четыре поля"); return; }
Console.WriteLine($"Маршрут: {v[0]}");
Console.WriteLine($"{v[2]} / зал {v[1]}");
Console.WriteLine($"Объект: {v[3]}");
