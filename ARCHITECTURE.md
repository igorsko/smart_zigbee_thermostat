# Architecture

The ESP32-C6 is intended to join an existing Zigbee network as a router. A temperature measurement client receives reports from explicitly configured sensor endpoints. Direct additional bindings must preserve coordinator bindings; device compatibility is a bench-test hypothesis.

Data flow: radio/provider -> validated sensor registry -> aggregation -> thermostat policy -> safety gate -> appliance profile -> output adapter. The proof of concept ends at diagnostic output, with no actuator.

Use stable IEEE identity plus endpoint, monotonic timestamps, bounded queues and explicit unavailable states. Keep radio callbacks short; process data in a single owning task or synchronized state store. Separate network management, persistence and control. Wi-Fi/802.15.4 coexistence must be measured before enabling both in production. Home Assistant is optional supervision, not a required control loop.
