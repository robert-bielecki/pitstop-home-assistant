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
