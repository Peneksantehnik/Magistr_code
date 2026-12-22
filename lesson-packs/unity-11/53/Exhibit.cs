public class Exhibit {
 public string Label { get; }
 public Exhibit(string label) { Label = label; }
}
public sealed class PhotoExhibit : Exhibit {
 public string ImageKey { get; }
 public PhotoExhibit(string label, string key) : base(label) { ImageKey = key; }
}
public sealed class TextExhibit : Exhibit {
 public string Caption { get; }
 public TextExhibit(string label, string caption) : base(label) { Caption = caption; }
}
public static class PracticeMain { public static void Main() {
Exhibit[] all = { new Exhibit("Стойка"), new PhotoExhibit("Лес","pine"), new TextExhibit("Письмо","Привет") };
foreach (Exhibit item in all) System.Console.WriteLine(item.Label);
} }
