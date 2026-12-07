#include "T1BatteryLevel.h"
#include <cassert>

int main() {
  assert(t1BatteryPercent(0) == -1);
  assert(t1BatteryPercent(2499) == -1);
  assert(t1BatteryPercent(4351) == -1);
  assert(t1BatteryPercent(2500) == 0);
  assert(t1BatteryPercent(3450) == 5);
  assert(t1BatteryPercent(3650) == 20);
  assert(t1BatteryPercent(3725) == 35);
  assert(t1BatteryPercent(3800) == 50);
  assert(t1BatteryPercent(4000) == 80);
  assert(t1BatteryPercent(4200) == 100);
  assert(t1BatteryPercent(4350) == 100);
  for (unsigned mv = 2501; mv <= 4350; ++mv)
    assert(t1BatteryPercent(mv) >= t1BatteryPercent(mv - 1));
}
