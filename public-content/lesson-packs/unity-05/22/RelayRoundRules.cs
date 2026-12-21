using System.Collections.Generic;
namespace Magistr.UnityL22
{
    public sealed class RelayRoundRules
    {
        private readonly HashSet<string> collected = new HashSet<string>(System.StringComparer.Ordinal);
        private double lastRespawn = double.NegativeInfinity;
        public int Score { get; private set; }
        public int Respawns { get; private set; }
        public bool Collect(string id)
        {
            if (string.IsNullOrWhiteSpace(id) || !collected.Add(id)) return false;
            Score += 2;
            return true;
        }
        public bool TryRespawn(double fixedTick)
        {
            if (fixedTick <= lastRespawn) return false;
            lastRespawn = fixedTick;
            Respawns++;
            return true;
        }
    }
}
