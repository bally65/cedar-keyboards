"""Set a readable product name. Preserve the board manufacturer's VID and PID."""

import usb_cdc, usb_midi, supervisor
from hardware import HW

usb_midi.disable()
usb_cdc.enable(console=True, data=True)
if hasattr(supervisor, "set_usb_identification"):
    supervisor.set_usb_identification(product=HW["model"] + " USB-C " + HW["side"])
