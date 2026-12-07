# 03 — Performance calculation

## Heat rate

Heat rate is fuel energy per unit of electrical energy produced:

```
heat_rate (kJ/kWh) = fuel_flow (kg/s) x LHV (MJ/kg) x 3600 / power (MW)
```

Worked example: 30 MW, 1.75 kg/s, LHV 48 MJ/kg gives
1.75 x 48 x 3600 / 30 = 10,080 kJ/kWh. This value is a test in
`tests/test_performance.py`.

## LHV efficiency

```
efficiency (%) = 3600 / heat_rate (kJ/kWh) x 100
```

For the example above: 3600 / 10,080 x 100 = 35.71 %.

Heat rate and efficiency are inverses of each other. Reporting both
is a convention: heat rate is the number operators trend, efficiency
is the number managers compare. A rising heat rate and a falling
efficiency are the same degradation seen from two sides.

## Inputs and checks

- Power, fuel flow and LHV must all be positive; otherwise the
  functions raise `ValueError`. A zero or negative input is a data
  problem, not a performance number, and it should fail loudly.
- LHV is the lower heating value. The synthetic data uses 48 MJ/kg
  for natural gas (illustrative; real fuel LHV varies with gas
  composition and must come from fuel analysis).
- The calculation is on daily averages. It does not correct for
  ambient temperature, part load, or humidity — those corrections
  belong in a performance-correction step, which this project
  deliberately does not claim to do. Ambient temperature is recorded
  in the data so the effect can be seen, not corrected away.
