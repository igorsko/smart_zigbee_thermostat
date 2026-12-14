# Functional safety

This experimental controller is not a certified safety device. The appliance retains all original safety controls. Do not connect any prototype to an appliance until its electrical interface, contact ratings, isolation, wiring and failure behavior have been verified by qualified personnel.

## Release gates
- Initial firmware is receive-only; no relay driver or appliance connection.
- Validate boot, brownout, watchdog, power loss, stuck contacts, invalid configuration, sensor loss and communication loss on a bench with dummy loads.
- Define safe contact state for each appliance profile; de-energized is not universally safe. For Thermorossi modulation, an open contact may restore higher output. Do not claim that a relay can guarantee safe shutdown.
- Never switch appliance mains or bypass interlocks. Do not use both Thermorossi inputs simultaneously without manufacturer confirmation.
- Reject unknown, invalid or stale measurements. Require explicit recovery after relevant faults; never infer that an appliance alarm is cleared.
- Record manual revision and hardware variant, and confirm cycle restrictions before enabling scheduling.
- No installation release without documented hardware validation and qualified review.
