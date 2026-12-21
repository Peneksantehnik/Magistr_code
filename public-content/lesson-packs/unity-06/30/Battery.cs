using System;
public sealed class Battery {
    public string Name { get; }
    public int Capacity { get; }
    public int Level { get; private set; }
    public Battery(string name,int capacity,int level) {
        if(capacity<0 || level<0 || level>capacity) throw new ArgumentOutOfRangeException();
        Name=name; Capacity=capacity; Level=level;
    }
    public bool TrySpend(int units) {
        if(units<0) throw new ArgumentOutOfRangeException(nameof(units));
        if(units>Level) return false;
        Level-=units; return true;
    }
    public void Charge(int units) {
        if(units<0) throw new ArgumentOutOfRangeException(nameof(units));
        Level+=Math.Min(units,Capacity-Level);
    }
}
