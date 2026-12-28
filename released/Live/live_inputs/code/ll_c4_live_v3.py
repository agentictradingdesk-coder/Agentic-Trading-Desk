"""ll_c4_live_v3.py = v2 + C4Coin.cut and C4Coin.pad: the samples kept on their clock (Scribe, live layer owner, 8 Dec 2026).
THE FAULT (8 Dec 2026, proven on the main process's warm parts state_inputs/main/main_parts/run=1796645411135628000/hour=*/main.pkl and its slot):
after the COLD start of 7 Dec 12:10Z the samples of every coin ran 3,180 s (53 min) ahead of their clock C4T: sample i is read at S0 + i s, so
each top was 53 min old at its sample and none was known (prod_C4 rule 4: a top at most 30 s old); C4 S01-S10 and C7 S01-S07 read TOP_HOLE
on every minute from 7 Dec 12:43Z, and every WARM start since carried the offset in its slot. THE INVARIANT: before the minute ending at T is
sampled, S0 + E s = T - 60 s. cut(E) lets go of the samples and blocks after E (samples ahead of their clock); pad(E) adds unknown samples up
to E (behind it). Both keep every array and list as add_block would have left them at E (tests/test_c4_align_v1.py).
  C4Coin(C4, S0, d0, seconds); .minute(pack); .value(sid); .rebase(keep_s, d0); .cut(E) -> blocks dropped; .pad(E) -> blocks added;
  .ahead_s(T) -> S0 + E - T in seconds (0 when on its clock)"""
import ll_c4_live_v2 as V2

S12 = V2.S12
US = 1_000_000


class C4Coin(V2.C4Coin):
    def ahead_s(self, T):
        return (self.S0 + self.E * US - T) // US

    def cut(self, E):
        """the samples after E and their blocks let go (E a whole minute of samples, below the current E)"""
        K = (self.E - E) // 60
        if K <= 0 or E % 60 or E < 0:
            return 0
        sl = slice(E + 1, self.E + 1)
        self.fday[sl] = -9; self.t[sl] = 0; self.arr[sl] = 0; self.num[sl] = 0; self.known[sl] = False
        self.unk[E + 2:self.E + 2] = 0
        del self.bsum[-K:]; del self.s60[-K:]; del self.bmax[-K:]; del self.p60[-K:]
        self.E = E; g = self.g; g.E = E; g.J = E // 60; g.cache = {}
        return K

    def pad(self, E):
        """unknown samples up to E (a minute with no top: every sample unknown, as a minute whose book held nothing)"""
        n = 0
        while self.E < E and self.E + 61 <= len(self.taus):
            self.minute({}); n += 1
        return n
