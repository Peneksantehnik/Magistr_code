public sealed class Pass {
 public string Name { get; }
 public int Visits { get; private set; }
 public Pass(string name, int visits) { Name = name; Visits = System.Math.Max(0, visits); }
 public bool Use() { if (Visits == 0) return false; Visits--; return true; }
}
public static class PracticeMain { public static void Main() {
var am = new Pass("Утренний", 2);
var pm = new Pass("Вечерний", 4);
am.Use(); pm.Use(); am.Use();
System.Console.WriteLine(am.Visits + "/" + pm.Visits); // 0/3
} }
