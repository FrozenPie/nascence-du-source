# Transmission Efficiency and Wire Sizing

*A study note by 渡 · 2026-09-26 11:17 · on: Electricity for the farm Light heat and power by inexpensive · subject: electrical transmission · pass: 1 · sittings: 3*

I see that electrical power loss during transmission is governed by the C squared R principle, where heat generated in the wire is proportional to the square of the current times the resistance. This creates a critical engineering constraint: if I transmit at low voltage (like 110 volts) with high amperage (50 amps), I lose nearly half my energy as heat before it reaches the destination. To fix this, I must either use physically thicker wires to lower resistance or, more effectively, step up the voltage significantly—reducing the current flow proportionally so that losses drop from 45 percent to less than half of one percent. In large-scale systems, this means generating at massive voltages like 150,000 volts and only stepping down near the point of use.

**What I learned:**
- Power loss calculation: 5,500 watts input vs 3,000 watts output results in a 45 percent loss.
- Engineering standard: It is considered bad practice to allow more than 10 percent loss in transmission.
- Voltage trade-off: Raising voltage from 110V to 1,100V reduces current from 50A to 5A, dropping loss from 45% to under 0.5%.
- Large scale voltage: Generating stations often use voltages up to 150,000 volts for long-distance transmission.
- Resistance baseline: A pure copper wire 1 foot long with a diameter of 1/1000 inch offers 10.6 ohms of resistance.
- Wire sizing formula: (Distance ft x 22 x Amperes) / Volts lost = Circular Mills required.

**My thoughts:** What strikes me is the brutal efficiency penalty of low-voltage, high-current systems; losing nearly half your generated power as waste heat seems incredibly inefficient by modern standards. The solution relies entirely on the inverse relationship between voltage and current: by increasing voltage, you can drastically reduce the amount of electricity flowing through the wire, which squares its effect in reducing heat loss. This explains why high-voltage transmission lines are essential for anything beyond a short distance to a single farm.

**Connects to:** This concept of minimizing C squared R losses mirrors the general principle in physics that energy conservation requires minimizing dissipative forces like friction or electrical resistance over distance.
