using System;
var countText = Console.ReadLine();
var state = Console.ReadLine();
if (!int.TryParse(countText, out int seats) || (state != "open" && state != "closed"))
    Console.WriteLine("Нужно целое число и open или closed");
else
    Console.WriteLine(state == "closed" ? "Закрыто" : seats <= 0 ? "Нет мест" : seats <= 3 ? "Мало мест" : "Есть места");
