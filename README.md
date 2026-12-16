# MI50 Bench Cooler (San Ace B97)

A 3D-printed cooling adapter that lets an **AMD Radeon Instinct MI50** — a passively-cooled *datacenter* accelerator — run on an open bench or in a normal case, instead of only inside a screaming 1U server.

![Full build](photo-3-build.jpg)

## Why bother

The MI50 is a terrible graphics card and a surprisingly sensible **AI** card, for exactly one reason: **32 GB of HBM2 for around $500** used. For running large language models locally, capacity beats speed — the first question is whether the model *fits*, and 32 GB holds a big quantized model with real context on one card.

The catch: it's AMD and old, so **no CUDA**, and ROCm has dropped it. But inference doesn't need CUDA — **llama.cpp's Vulkan backend** runs it fine, no ROCm required. It won't win races (mid-pack card), but it serves big models at a usable pace for a fraction of the cost-per-gigabyte of anything else.

It also, improbably, has a working **micro-DisplayPort** — most Instinct cards give you no display at all — so it will technically drive one monitor. The only thing it's missing is the hurricane of airflow it was designed around. That's what this adapter rebuilds.

![Display output](photo-1-display.jpg)

---

## ⚠️ READ THIS FIRST — fan power

**Do NOT plug the blower into a motherboard fan header.** The fan used here (San Ace **9BMB12P2K01**) is rated **12 V, 3.4 A (~41 W)** on its label — many times what any motherboard header (~1 A) can supply. You *will* destroy the header.

**Power it directly from the PSU:** a **Molex (or SATA) connector → a powered 12 V PWM fan controller rated for ≥3.4 A plus the startup surge → the fan.** A motherboard header may carry the **PWM/tach signal only**, never the 12 V supply current.

A 300 W passive card with a dead or underpowered fan overheats fast — disable any "fan stop," run full-speed first, and set a fan-failure response.

---

## The fan

**Sanyo Denki San Ace B97, model 9BMB12P2K01** — a 97 mm, 12 V, 4-wire PWM blower rated **3.4 A** on the label (the high-power B97 variant). It moves the ~21 CFM needed to carry 300 W through the stock fin stack, at the cost of real noise (~56 dBA class).

> **Note:** the original build notes reference the lower-power `9BMB12P2F01` (~0.9 A). The unit actually fitted and photographed here is the **9BMB12P2K01 at 3.4 A** — size the controller and wiring for 3.4 A. Sanyo Denki San Ace blower series: https://products.sanyodenki.com/en/sanace/dc/blower/ — confirm the exact variant's current before buying a controller.

Wiring: **red +12 V, black ground, yellow tach, brown PWM (25 kHz)**.

## Files

| File | What it is |
|---|---|
| `01-MI50-plate.stl` / `.step` | Mounting plate — **print this first**; it doubles as a card fit-gauge |
| `02-B97-duct.stl` / `.step` | Blower duct, shaped for the San Ace B97 |
| `Test-outlet-ring.stl` / `.step` | Gauge to check the blower outlet fit before the long duct print |
| `MI50-assembly.step` | Both printed parts shown in mating position |
| `build.py` | Parametric source (Python, `cadquery-ocp 7.8`) |
| `Build-notes.txt` | Full dimensions, datums, hole centres, thermal math |
| `photo-1..4-*.jpg` | Reference photos (display out, card + duct, full build, mounting detail) |

## Printing

- **Filament: ASA** (heat-resistant) — enclosed printer or a high-temp print service. PLA will sag.
- 0.2 mm layers, 4 perimeters.
- Plate: flat. Duct: broad card-face down, removable supports under the external lugs; check the inner taper in your slicer and remove all loose strands.

## Assembly (summary — see `Build-notes.txt` for the detail)

![Mounting detail](photo-4-mount.jpg)

1. **Power disconnected.** Fit the plate with the four matching card fasteners (M3, low-profile heads; preserve the original thread engagement through the 3 mm plate). All holes must line up freely; dry-fit **both 8-pin plugs and their latches** and route leads out of the open side of the notch before the duct widens. Stop if any plug is loaded or the plate masks the intake.
2. Fit the duct to the plate with two **M3×12** through-bolts + nuts in the outer ears, nuts on the card side and outside the cooler edges. Check board clearance before tightening. Seal gaps with removable heat-resistant tape; keep screws, tape and wiring clear of the fins and PCB.
3. Seat the blower with the air arrow pointing **into** the card. Secure with long (250 mm+) 2.5 mm cable ties through the side tunnels and the blower ears, loops along the perimeter and clear of the rotor. **Add a chassis tether** at a spare fan ear to carry the blower's weight.
4. Wire the controller per the warning above. Confirm exhaust at the I/O bracket and a stable tach before any load.

## Getting Vulkan to see all 32 GB (Linux / RADV)

A gotcha worth knowing before you count on the capacity: on Linux with the open **RADV (Mesa)** driver, the MI50 does **not** present its 32 GB as one pool. Because the card has a 16 GB PCIe BAR, RADV exposes the memory as **two separate ~16 GB device-local heaps**, not a single 32 GB heap.

An application that naively allocates from "the largest device-local heap" will only ever see **16 GB** — and the card looks like a 16 GB part. To use the full 32 GB, the runtime has to be **heap-aware** and allocate across *both* device-local heaps.

**If a tool reports 16 GB where you expected 32, this split is why** — verify your Vulkan runtime/driver spans both heaps before concluding the card is "only" 16 GB.

## Thermal note (honest)

The ~21 CFM figure is a **heat-balance calculation** (300 W, 25 °C bulk air rise), **not** a measured junction temperature — no pressure-loss curve or verified temperatures exist for this assembly yet. Treat this as a **prototype**: start at full fan, raise load in steps while watching GPU edge / junction / HBM / board power (Linux `amdgpu` hwmon), and stop on throttling or any temperature climbing toward a critical limit. Build and run at your own risk.

## Credit

The plate's mounting pattern is adapted from a community MI50 cooler adapter: https://github.com/issuj/mi50-sunon-efb0251s3-c010-s9a — thanks to that author. The B97 duct is original to this project.

## License

Released into the public domain under **[CC0 1.0 Universal](LICENSE)** — do whatever you want with it, no permission or attribution required (though a credit is always appreciated).
