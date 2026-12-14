# Pitstop for Home Assistant

Shows your Pitstop vehicles in Home Assistant: odometer, reminders that are due, and when each vehicle was last filled up (or charged) and serviced. It only reads; nothing is written back.

**Closed testing.** This is the Home Assistant integration for [Pitstop](https://mypitstop.app), the vehicle log app. It is being tested with a few people before Pitstop 1.3; the server only answers accounts on the tester list, so it does nothing for anyone else yet.

## Install
Home Assistant 2026.11 and newer have HACS built in, as the **Marketplace**. Older versions use the separate HACS add-on. Either way you add this repository as a custom repository:

**Home Assistant 2026.11 or newer**
1. Settings, Marketplace, **Add from link** (top right). Enter `https://github.com/robert-bielecki/pitstop-home-assistant`. If asked for the type, choose Integration. If it asks you to connect GitHub, do that first.
2. Install Pitstop, then restart Home Assistant.

**Older versions with HACS**
1. HACS, menu (three dots), Custom repositories: add `https://github.com/robert-bielecki/pitstop-home-assistant`, category Integration.
2. Install Pitstop, then restart Home Assistant.

**Then (both)**
3. Settings, Devices & services, Add integration, Pitstop.
4. Make a token on the Pitstop web app, `https://mypitstop.app/labs/home-assistant` (testers only, a Premium account is needed), copy it (it is shown once) and paste it in Home Assistant. Leave the server address as it is.

## What you get
One device per vehicle, with these sensors (and, for a connected car, battery, charging and driving too):

| Sensor | State |
| --- | --- |
| Odometer | kilometres (Home Assistant shows your own units) |
| Reminders due | how many are overdue; the attribute `reminders` lists title, due date and due kilometres |
| Last fill-up or charge | date and time |
| Last service | date and time |

Data refreshes every 15 minutes. A vehicle added in the app appears by itself; one that is deleted or archived turns unavailable.

## The vehicle card
The integration brings its own dashboard card, so there is nothing to install or add as a resource: a compact card: name, battery, a status chip (Charging with the power in kW, Driving or Parked) and the plate on the left, a small photo of the vehicle on the right, and a slim row for the odometer, last drive, last charge and what is due. A vehicle without a connected car shows the photo, the odometer, the average consumption and what is due.

Add it: open a dashboard, Edit, **Add card**, search for **Pitstop vehicle**, and choose the vehicle in the **Vehicle** field (it lists your Pitstop vehicles). In a sections dashboard the card fills the size you give it (4 rows high to start with; make it taller and the photo grows). Tap a number, the battery bar or the status chip to see its history graph. In YAML:

```yaml
type: custom:pitstop-card
device: <the vehicle's device id, easiest to pick in the editor>
name: My car   # optional
```
A card from 0.3.0 that names an entity (`entity: image.my_car_photo`) keeps working.

If the card is not offered after an update, reload the page (Ctrl+F5, or clear the app cache on the phone).

## Writing to Pitstop (0.4.x, a token that can write)
Make the token with **Can write too** switched on. Then Home Assistant can put numbers into Pitstop; they show up on your phone and the web like entries you typed yourself.

- **Odometer (set)**: a number entity per vehicle. It never goes down, and a jump of more than 5 000 km is refused (a wrong unit or a typo).
- **`pitstop.set_odometer`**: `km`. Target any entity of the vehicle.
- **`pitstop.add_fill_up`**: `amount` (litres), `cost`, `currency`, `kind` (`fuel` or `lpg`), `full_tank`, `odometer`, `date`, `place`, `note`, `ref`.
- **`pitstop.add_charge`**: `amount` (kWh from the charger), `cost`, `currency`, `start`, `end`, `odometer`, `battery_start`, `battery_end` (percent), `battery_kwh`, `place`, `note`, `ref`.

### The add card (0.4.1)
For the same thing without writing YAML: open a dashboard, Edit, **Add card**, search for **Pitstop: add entry**, and choose the vehicle. The card has a tab for each thing the vehicle can take:

- **Odometer**: the current reading to change.
- **Fill-up** (every vehicle but a pure electric one): litres, cost, a Petrol / diesel or LPG choice for an LPG vehicle, "Filled to full", and optionally the odometer, the time and the place.
- **Charge** (electric and plug-in hybrid): energy in kWh, cost, battery at the start and at the end, and optionally the odometer, the time and the place.

A comma works as a decimal point. Empty optional fields are left out, so the vehicle's own defaults apply (the currency of its latest entry, now as the time). A refused value is shown under the button in red, the form keeps what you typed, and pressing Save again is safe: one form keeps one `ref`, so a retry after a bad connection adds the entry once. With a read-only token the card says so instead of showing a form that cannot work. It is a form for one-off entries; an automation that adds charges by itself should call the services below.

Only `amount` is required. Left out: the currency of the vehicle's latest entry, now as the date, and the vehicle's odometer. `ref` is any text that is the same for the same event; sending it twice adds it once, so an automation may retry safely. A vehicle only takes the kinds it uses (a petrol car cannot take a charge). You must be allowed to edit the vehicle (owner or editor), the account must be on Premium, and there is a limit of 120 writes an hour per token. A refused value comes back as a message in Home Assistant (for example "The odometer is 52340 km already; it cannot go down.").

```yaml
action:
  - service: pitstop.add_charge
    target:
      entity_id: sensor.my_car_odometer
    data:
      amount: "{{ states('sensor.wallbox_session_energy') | float }}"
      cost: "{{ (states('sensor.wallbox_session_energy') | float * 1.21) | round(2) }}"
      place: Home
      ref: "{{ now().strftime('%Y%m%d%H%M') }}"
```

## Changing the token or the address later (0.4.2)
Settings, Devices & services, Pitstop, the three dots, **Reconfigure**. Change the server address, the token or both; leave the token empty to keep the current one. Use it to move to a token made with **Can write too**, so the Odometer (set) number and the writing services appear. The new token is checked first; if the server refuses it, nothing changes. The vehicles, their entities and your dashboard cards stay as they are, so there is nothing to remove and add again. A token works only with the address of the account that made it.

## If it stops
- **Token revoked**: Home Assistant asks for a new one (Repairs / re-authenticate).
- **Account not on Premium**: the sensors keep their last value and show an error in the log until the plan is renewed.

## Automation example
```yaml
trigger:
  - platform: numeric_state
    entity_id: sensor.my_car_reminders_due
    above: 0
action:
  - service: notify.mobile_app_phone
    data:
      message: "{{ state_attr('sensor.my_car_reminders_due', 'reminders') | map(attribute='title') | join(', ') }} is due"
```
