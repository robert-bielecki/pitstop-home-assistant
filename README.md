# Pitstop for Home Assistant

Shows your Pitstop vehicles in Home Assistant: odometer, reminders that are due, and when each vehicle was last filled up (or charged) and serviced. With a token that can write, it also sets the odometer and adds fill-ups and charges.

**Beta.** This is the Home Assistant integration for [Pitstop](https://mypitstop.app), the vehicle log app. It works for every Pitstop account on Premium, because the data has to be in the cloud for Home Assistant to read it. It is a beta: it works, but details may still change. Please report what you find as an [issue](https://github.com/robert-bielecki/pitstop-home-assistant/issues) or from the Pitstop app.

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
4. Make a token in Pitstop: in the app, Settings, **Home Assistant**, or on the web app, Settings, Home Assistant (`https://mypitstop.app/labs/home-assistant`). A Premium account is needed. Copy the token (it is shown once) and paste it in Home Assistant. Leave the server address as it is.

## What you get
One device per vehicle, with these sensors (and, for a connected car, battery, charging and driving too):

| Sensor | State |
| --- | --- |
| Odometer | kilometres (Home Assistant shows your own units) |
| Reminders due | how many are overdue; the attribute `reminders` lists title, due date and due kilometres |
| Last fill-up or charge | date and time |
| Last service | date and time |

Data refreshes every 15 minutes. A vehicle added in the app appears by itself; one that is deleted or archived turns unavailable.

## Adding the cards to a dashboard
The integration brings its own two cards, so there is nothing to install and no resource to add. They are registered when Home Assistant starts. If a card is not offered after an update, reload the page (Ctrl+F5, or clear the app cache on the phone).

The pictures below are made with sample data (a made-up car, plate and numbers) and the default Home Assistant colours, so yours will take your theme.

### The vehicle card (reads)
<p>
  <img src="docs/images/card-vehicle-dark.png" width="420" alt="The Pitstop vehicle card in a dark theme: name, battery, a Charging chip, plate, photo and odometer, last drive, last charge and due reminders">
  <img src="docs/images/card-vehicle-light.png" width="420" alt="The same card in a light theme">
</p>

Name, battery, a status chip (Charging with the power in kW, Driving or Parked) and the plate on the left, a small photo of the vehicle on the right, and a slim row for the odometer, last drive, last charge and what is due. A vehicle without a connected car shows the photo, the odometer, the average consumption and what is due.

1. Open a dashboard and press **Edit** (the pencil, top right), then **Add card**.
2. Search for **Pitstop vehicle** and pick it.
3. In the **Vehicle** field choose your vehicle (it lists your Pitstop vehicles). Optionally type a name.
4. **Save**.

In a sections dashboard the card fills the size you give it (4 rows high to start with; make it taller and the photo grows). Tap a number, the battery bar or the status chip to see its history graph. In YAML (Add card, **Manual**):

```yaml
type: custom:pitstop-card
device: <the vehicle's device id, easiest to pick in the editor>
name: My car   # optional
```
A card from 0.3.0 that names an entity (`entity: image.my_car_photo`) keeps working.

### The add card (writes)
This one needs a token with **Can write too** (see below). With a read-only token it says so instead of showing a form.

1. Edit the dashboard, **Add card**, search for **Pitstop: add entry** and pick it.
2. Choose the vehicle in the **Vehicle** field.
3. **Save**. The card shows a tab for each thing that vehicle can take.

```yaml
type: custom:pitstop-add-card
device: <the vehicle's device id, easiest to pick in the editor>
name: My car   # optional
```

It has a tab for each thing the vehicle can take, so a petrol car is not offered a charge:

| Vehicle | Tabs |
| --- | --- |
| Electric | Odometer, Charge |
| Plug-in hybrid | Odometer, Fill-up, Charge |
| Petrol, diesel, LPG and the rest | Odometer, Fill-up |

<p>
  <img src="docs/images/card-add-odometer-dark.png" width="280" alt="The Odometer tab: one number field and Save">
  <img src="docs/images/card-add-fill-dark.png" width="280" alt="The Fill-up tab: litres, cost, odometer, time, place and Filled to full">
  <img src="docs/images/card-add-charge-dark.png" width="280" alt="The Charge tab: energy in kWh, cost, battery at start and end, odometer, time, place">
</p>

- **Odometer**: the current reading to change. It never goes down, and a jump of more than 5 000 km is refused.
- **Fill-up**: litres, cost, a Petrol / diesel or LPG choice for an LPG vehicle, "Filled to full", and optionally the odometer, the time and the place.
- **Charge**: energy in kWh, cost, battery at the start and at the end, and optionally the odometer, the time and the place.

A comma works as a decimal point. Empty optional fields are left out, so the vehicle's own defaults apply (the currency of its latest entry, now as the time). A refused value is shown under the button in red, the form keeps what you typed, and pressing Save again is safe: one form keeps one `ref`, so a retry after a bad connection adds the entry once. The entry shows up on your phone and on the web like one you typed yourself. It is a form for one-off entries; an automation that adds charges by itself should call the services below.

<img src="docs/images/card-add-charge-light.png" width="280" alt="The Charge tab in a light theme">

## Writing to Pitstop (0.4.x, a token that can write)
Make the token with **Can write too** switched on. Then Home Assistant can put numbers into Pitstop; they show up on your phone and the web like entries you typed yourself.

- **Odometer (set)**: a number entity per vehicle. It never goes down, and a jump of more than 5 000 km is refused (a wrong unit or a typo).
- **`pitstop.set_odometer`**: `km`. Target any entity of the vehicle.
- **`pitstop.add_fill_up`**: `amount` (litres), `cost`, `currency`, `kind` (`fuel` or `lpg`), `full_tank`, `odometer`, `date`, `place`, `note`, `ref`.
- **`pitstop.add_charge`**: `amount` (kWh from the charger), `cost`, `currency`, `start`, `end`, `odometer`, `battery_start`, `battery_end` (percent), `battery_kwh`, `place`, `note`, `ref`.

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
- **"Custom element doesn't exist: pitstop-add-card"** (or `pitstop-card`): Home Assistant is showing an older copy of the card file. The add card came with 0.4.1. Check that Pitstop is at 0.4.1 or newer (HACS, or Settings, Devices & services, Pitstop), **restart Home Assistant** (the card address is set at start-up, so a reload of the integration is not enough), then reload the page with Ctrl+F5, or clear the app cache on the phone. To check what your Home Assistant serves, open `http://<your-home-assistant>:8123/pitstop/pitstop-card.js` in a browser and look for `pitstop-add-card`; if it is not there, the old file is still installed. Since 0.4.3 the add card is registered even when another copy of the card file (an old dashboard resource, for example) loaded first, so look under Settings, Dashboards, Resources for a leftover Pitstop entry and remove it.
- **Token revoked**: Home Assistant asks for a new one (Repairs / re-authenticate).
- **Account not on Premium** (or the plan has ended): the sensors and cards show as paused, a notice appears under Settings, Repairs, and the services say that Premium is needed. Nothing is lost and nothing has to be set up again: it resumes by itself after the plan is renewed, within a few minutes.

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
