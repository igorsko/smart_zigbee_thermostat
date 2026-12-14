# Proof-of-concept acceptance plan

Hardware: ESP32-C6 development board, USB data cable, existing Zigbee coordinator and at least two temperature sensors. No relay or stove connected.

1. Record sensor make/model, firmware, coordinator software and Zigbee channel without publishing private identifiers.
2. Join as a router through normal permit-join; retain existing network and sensor pairings.
3. Discover temperature measurement cluster 0x0402 server endpoints; configure an additional unicast binding to the controller client endpoint only where supported. Preserve existing reporting configuration and bindings; wake battery devices as needed.
4. Log source identity, endpoint, measured value and monotonic reception time. Reject invalid sentinel values and unknown sources.
5. Verify two independent streams and continued coordinator reception. Compare readings against HA.
6. Stop HA separately from the coordinator and test report continuity. Test coordinator power loss separately; survival depends on routing and parent relationships.
7. Reboot controller and verify network persistence and recovery. Remove one sensor and verify stale readings are excluded; all stale must yield unavailable.
8. Record outcomes per sensor model. Remove only bindings added by this experiment if rolling back.

Acceptance requires real bench evidence, not merely a successful firmware build. No appliance connection during this milestone.
