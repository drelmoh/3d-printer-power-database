# How the numbers were made

## Where the printer list comes from

- [Marlin example configurations](https://github.com/MarlinFirmware/Configurations/tree/1056533cd1fbeb71f13e3539362d188b52a12c36/config/examples)
- [OrcaSlicer printer profiles](https://github.com/SoftFever/OrcaSlicer/tree/c59fa83fc86e6d67284565c9e4c844ce3b685d20/resources/profiles)
- [Cura printer definitions](https://github.com/Ultimaker/Cura/tree/8169ee22b0a4a6d7b9c740586c6d35ada726cca4/resources/definitions)
- A few printers that only appear in the power sources

Different names for the same printer were merged, and so were versions that only change the control board, nozzle, extruder count or print mode. Marlin entries that are not printers were left out, such as bare control boards, CNC machines, foam cutters, a pancake printer and test setups.

## Which number is used

1. The company's own average for PLA, if there is one.
2. If not, the average of the measured readings.
3. If not, a second-hand reading.
4. If not, an estimate.

Every reading is kept in the `readings` list, even when a better one is used. Readings from different people are not perfectly comparable, because bed temperature, print speed and room temperature all change the result.

## Estimates

Most estimates use the bed size:

    watts = 55 + 9.5 x bed area in units of 100 cm2

The result is rounded to the nearest 5 W. The formula was fitted to the 73 printers here that have both a reading and a bed size.

To test it, each of those printers was estimated without using its own reading. The typical miss was 33 W, and 1 in 5 missed by more than 56 W. That is only a little better than guessing the same number for every printer, so treat estimates as rough.

A few estimates copy a printer built on the same machine. Those rows say so.

No estimate is given when:

- the bed is much smaller or bigger than any printer with a reading
- no heated bed is listed
- it is a special machine, such as an industrial, food, clay or resin printer

## Left out on purpose

[Stimalo's table](https://stimalo.com/blog/3d-printer-real-power-consumption/) says the Bambu Lab A1 mini averages 180-220 W. Bambu Lab lists that printer's maximum as 150 W, so none of that table is used.

Maximum power and power supply ratings are not used as averages. Printers only reach them for a short time while heating up.
