public abstract class Display { public abstract string Show(); }
public sealed class MorningDisplay : Display { public override string Show() => "Утро"; }
public sealed class NightDisplay : Display { public override string Show() => "Ночь"; }
public sealed class RainDisplay : Display { public override string Show() => "Дождь"; }
public sealed class FogDisplay : Display { public override string Show() => "Туман"; }
public static class PracticeMain { public static void Main() {
Display[] all = { new MorningDisplay(), new NightDisplay(), new RainDisplay(), new FogDisplay() };
foreach (Display item in all) System.Console.WriteLine(item.Show());
} }
