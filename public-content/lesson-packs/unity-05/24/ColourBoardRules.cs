using System.Collections.Generic;
namespace Magistr.UnityL24
{
    public struct ColourTile
    {
        public readonly string ParentId, Colour;
        public readonly bool OnBoard;
        public ColourTile(string parentId,string colour,bool onBoard){ParentId=parentId;Colour=colour;OnBoard=onBoard;}
    }
    public sealed class ColourBoardRules
    {
        private readonly double delay;
        private double next = double.NegativeInfinity;
        public int Score { get; private set; }
        public bool IsPaused { get; set; }
        public bool IsFinished { get; private set; }
        public ColourBoardRules(double delaySeconds=0.25){delay=System.Math.Max(0,delaySeconds);}
        public void Finish() { IsFinished=true; }
        public int Stamp(string colour,IEnumerable<ColourTile> sample,double time,bool newPress)
        {
            if (!newPress || IsPaused || IsFinished || time<next || string.IsNullOrEmpty(colour) || sample==null) return 0;
            next=time+delay;
            var ids=new HashSet<string>(System.StringComparer.Ordinal);
            foreach(var tile in sample)
                if(tile.OnBoard && tile.Colour==colour && !string.IsNullOrEmpty(tile.ParentId))
                    ids.Add(tile.ParentId);
            Score+=ids.Count;
            return ids.Count;
        }
    }
}
