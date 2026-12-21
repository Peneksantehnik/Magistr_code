using System;
public static class RaceTimes {
    public static (int Count, int? Best, int[] Attempts) Measure(int[] times) {
        if(times.Length==0) return (0,null,Array.Empty<int>());
        int best=times[0];
        foreach(int time in times) if(time<best) best=time;
        var attempts=new System.Collections.Generic.List<int>();
        for(int i=0;i<times.Length;i++) if(times[i]==best) attempts.Add(i+1);
        return (times.Length,best,attempts.ToArray());
    }
}
