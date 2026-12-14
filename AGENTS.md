# Development rules

- Use small pull requests, regression tests and semantic versions. Merge only after required CI succeeds; never claim an unobserved result.
- Preserve existing files/history; create backup references before edits.
- Keep the thermostat core independent from radio, network and relay drivers.
- No physical actuator in the initial proof of concept. Never bypass appliance protections or switch its mains supply.
- Verify exact manufacturer documentation, electrical interface and failure states before enabling any outputs. Simultaneous Thermorossi inputs prohibited until manufacturer confirmation.
- Treat sensor reports as untrusted; validate identity, range, freshness and configuration. Use monotonic time for freshness.
- Never publish credentials, Zigbee network keys or private device identifiers.
- Review dependency licenses, especially binary Zigbee SDK components, before redistribution.
- Document hardware tests separately from automated build/test results.

## Embedded development

- Use bounded buffers and queues, explicit ownership and checked return values. Avoid blocking Zigbee callbacks; synchronize shared state.
- Pin toolchain and dependencies; commit reproducible configuration and dependency locks where applicable.
- Test sensor validation, timeouts, reboot and fault transitions on host and target where applicable.
- Authenticate local configuration and OTA; verify update integrity and recovery before deployment.
- Follow SAFETY.md and SECURITY.md; keep local instructions in ignored AGENTS.local.md, never store secrets in Git.
