# Grove42 Snap · Rev G

[Interactive switch replacement](https://bally65.github.io/cedar-keyboards/snap.html) · [Adjustable mounting](https://bally65.github.io/cedar-keyboards/slide.html) · [Full kit](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Snap-kit.zip) · [Chinese instructions](https://github.com/bally65/cedar-keyboards/blob/main/SNAP.zh-TW.md)

This is a pre-production, unbuilt design. The builder solders the sockets, diodes and both controllers, fits the plates and supports, provisions both hands and tests the complete assembly. Only a fully assembled set offers a solder-free end-user experience.

**First use.** Connect each hand to a separate USB data port or both to a data hub. Each is an independent USB keyboard. Do not connect them directly. Keep the cables slack. The lid covers the headers, controller and lid screws. No exposed inter-hand matrix wiring is needed.

**Switches.** Disconnect both USB cables. Use a cap puller, then squeeze the front and rear clips with an MX puller. Lift along the local axis. Remove nearby caps first if needed. Check the new contacts are straight before pressing gently into place. Stop at unexpected resistance or any socket or board movement. Do not pry on the socket. Use matching plate-latching three- or five-pin MX contact switches. Hall, optical and low-profile switches are incompatible. Check actual pin thickness before use.

**Controls.** Hold left Fn with Q–T for 1–5. Tap right Fn, release, then hold it again within 220 ms with Y–P for 6–0. Hold right Fn with H/J/K/L for arrows. Each hand can access all three layers independently. See the [USB-C guide](https://github.com/bally65/cedar-keyboards/blob/main/TYPEC.md) for optional cross-hand Fn sharing, programming and limitations. On each KB2040 install the seven files from its own L/CIRCUITPY or R/CIRCUITPY directory. Keep hardware.py specific to its hand. Use a complete matching keymap.json on both. The older single-controller firmware will not scan these boards correctly.

**Mechanical choices.** The kit includes the standard palm trays, removable 5° and 10° stands and the dished 1u cap family. Use flat feet that clear all hardware or a pair of matching stands. The optional Slide kit replaces both trays and their supports. It adds independently clamped spacing and yaw, five tenting choices and adjustable palm contact. Intra-hand finger spacing is fixed. Choose finger curvature and thumb inclination before ordering the FPCs.

**Personalized build.** Save a ten-parameter JSON from [Arc](https://bally65.github.io/cedar-keyboards/arc.html). Follow START.txt in the [builder](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Snap-builder.zip), using Python 3.12 and KiCad CLI 10.0.9. Run the following in a new directory after extracting the package.

```sh
python hardware/snap/build.py Grove42-Arc-fit.json --out my-snap
```

Keep the circuits, bends, artwork, assembly coordinates, decks, beds, grids, shims, covers and new 1:1 guide together. Obtain the unchanged trays, caps and firmware from the full kit. See [assembly review](https://github.com/bally65/cedar-keyboards/blob/main/hardware/snap/ORDER.md) for the drawing references, substrate and support tolerances, assembly sequence, service access and bench gates. A standard profile's printouts do not represent a different hand shape. The older wired and direct-solder profiles use different assemblies.
