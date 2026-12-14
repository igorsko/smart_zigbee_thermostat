# Thermorossi Slimquadro 9 Evo interface requirements

Source: https://www.thermorossi.com/upl/Manuale%20SlimQuadro%209%20EVO.pdf (printed pp. 19–20, sections 7–7.2; reviewed 2026-12-14; declaration dated 2021-09-20).

Manufacturer specifies CN7 terminals 7–8 for room thermostat, normally-open voltage-free contact, minimum 2 °C hysteresis. During WORK, closure requests minimum combustion and fan; opening restores original settings. External room thermostat is incompatible with Room Control. Internal scheduling may be used. CN7 9–10 is an alternative external schedule input, not a temperature-driven switch; max three programmed cycles and internal CRONO disabled in that mode. Never inject voltage into either input.

Design scope: modulation only for first appliance prototype. No second populated output and no NC connection. The manufacturer requires qualified installation with appliance disconnected before wiring. Input sensing voltage/current, insulation classification and exact board revision are not established by this document; qualified verification and manufacturer clarification are required before relay selection and any installation. The controller does not guarantee safe shutdown or replace any protection. Do not connect during bench tests.
