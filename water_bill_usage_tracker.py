# Notes: usage in kilolitres (KL); 1 KL = 1,000 litres.
# Slab tariffs reward conservation: early units are cheapest.
# The first slab here is free, as in some Indian city schemes.
# Fixed charges apply even at zero consumption.
# A sudden 1.6x jump over the median suggests a hidden leak.
# Per-capita litres/day lets households of any size compare.
"""Household water usage tracking with slab tariff billing."""
import statistics
from dataclasses import dataclass

# (upper limit in kilolitres, rupees per kilolitre); None = unlimited
SLABS = [(10, 0.0), (20, 12.0), (30, 25.0), (None, 45.0)]
FIXED_CHARGE = 80.0

def bill_rupees(kilolitres):
    remaining, previous, total, breakdown = kilolitres, 0.0, FIXED_CHARGE, []
    for limit, rate in SLABS:
        width = remaining if limit is None else min(remaining, limit - previous)
        if width > 0:
            total += width * rate
            breakdown.append((width, rate, width * rate))
            remaining -= width
        if limit is not None: previous = limit
        if remaining <= 0: break
    return total, breakdown

@dataclass
class Household:
    members: int
    monthly_kl: dict
    def per_capita_lpd(self, month, days=30):
        return self.monthly_kl[month] * 1000 / self.members / days
    def average_kl(self): return statistics.mean(self.monthly_kl.values())
    def alerts(self):
        values = list(self.monthly_kl.values())
        med = statistics.median(values)
        return [f"{m}: {v:.1f} KL is {v/med:.1f}x the median - check for leaks"
                for m, v in self.monthly_kl.items() if v > med * 1.6]

def benchmark(lpd):
    return "below WHO basic 50" if lpd < 50 else "healthy range" if lpd <= 135 else "high - conserve"

def main():
    home = Household(members=5, monthly_kl={
        "Jan":14.2,"Feb":13.5,"Mar":16.8,"Apr":19.4,"May":22.1,"Jun":31.5})
    print("Water Bill Usage Tracker (5 members)")
    print(f"{'Month':<7}{'KL':>7}{'Bill Rs':>10}{'L/person/day':>15}")
    for month, kl in home.monthly_kl.items():
        total, _ = bill_rupees(kl)
        print(f"{month:<7}{kl:>7.1f}{total:>10.0f}{home.per_capita_lpd(month):>15.0f}")
    print(f"\nAverage: {home.average_kl():.1f} KL/month")
    print(f"June per-capita use: {home.per_capita_lpd('Jun'):.0f} L/day ({benchmark(home.per_capita_lpd('Jun'))})")
    for alert in home.alerts(): print("ALERT:", alert)
    total, parts = bill_rupees(31.5)
    print("\nJune bill breakdown (fixed charge Rs 80 included):")
    for width, rate, amount in parts:
        print(f"  {width:.1f} KL @ Rs {rate:.0f}/KL = Rs {amount:.0f}")
    print(f"  Total: Rs {total:.0f}")

if __name__ == "__main__":
    main()
