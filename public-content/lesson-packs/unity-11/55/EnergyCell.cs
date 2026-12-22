public sealed class EnergyCell {
 public int Energy { get; private set; }
 public EnergyCell(int initial) { Energy = System.Math.Max(0, System.Math.Min(100, initial)); }
 public bool Spend(int n) { if (n <= 0 || n > Energy) return false; Energy -= n; return true; }
 public bool Charge(int n) { if (n <= 0) return false; Energy += System.Math.Min(n, 100 - Energy); return true; }
}
public static class PracticeMain { public static void Main() {
var e = new EnergyCell(98);
e.Charge(8); System.Console.WriteLine(e.Energy); // 100
e.Spend(100); System.Console.WriteLine(e.Energy); // 0
System.Console.WriteLine(e.Spend(1)); // False
} }
