# Hardware verification gates

A0: inspect board revision, verify USB power and serial access, join existing network, collect two sensor streams, compare range and temperature reporting. No actuator.

A1: dummy low-voltage circuit only. Verify default-disabled driver at boot/reset/brownout, contact state with power loss, watchdog, disconnection, stuck contacts, relay switching interference, supply current margin, antenna performance, thermal behavior and enclosure strain relief. Record instruments and measurements. Test contact continuity and isolation within component specifications; no improvised mains/high-voltage test.

Before appliance trial: qualified review of actual board variant, manufacturer input electrical ratings, relay minimum switching load and isolation, cable routing, supported contact polarity, behavior on failure and original controls including WiNET/Room Control compatibility. Approval required before fabrication release or appliance use. No gate passed yet.
