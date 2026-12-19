// Run: node tests/card-add.test.mjs   (no Home Assistant and no browser needed: the card file is loaded with stand-ins for the DOM)
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const defined = {};
const sandbox = {
  window: { customCards: [] },
  HTMLElement: class {},
  customElements: { get: (n) => defined[n], define: (n, c) => { defined[n] = c; } },
  document: { createElement: () => ({}) },
  CustomEvent: class {},
  Intl,
};
sandbox.window.window = sandbox.window;
vm.createContext(sandbox);
vm.runInContext(readFileSync(new URL('../custom_components/pitstop/www/pitstop-card.js', import.meta.url), 'utf8'), sandbox);
const P = sandbox.window.__pitstop;
// The card runs in its own context (its objects have another prototype), so compare what they say, not what they are.
const plain = (v) => JSON.parse(JSON.stringify(v ?? null));
const buildCall = (...a) => plain(P.buildCall(...a));
const tabsFor = (...a) => plain(P.tabsFor(...a));
const { readNumber, readWhen } = P;

assert.ok(defined['pitstop-card'] && defined['pitstop-add-card'] && defined['pitstop-card-editor'], 'both cards and the editor are registered');
assert.equal(sandbox.window.customCards.length, 2);

// An older copy of the file (a leftover dashboard resource, a cached copy) got there first and defined `pitstop-card`:
// the add card must still be registered, and nothing is listed twice.
{
  const early = { 'pitstop-card': class OldCard {} };
  const old = {
    window: { customCards: [{ type: 'pitstop-card', name: 'Pitstop vehicle' }] },
    HTMLElement: class {},
    customElements: { get: (n) => early[n], define: (n, c) => { early[n] = c; } },
    document: { createElement: () => ({}) },
    CustomEvent: class {},
    Intl,
  };
  old.window.window = old.window;
  vm.createContext(old);
  vm.runInContext(readFileSync(new URL('../custom_components/pitstop/www/pitstop-card.js', import.meta.url), 'utf8'), old);
  assert.ok(early['pitstop-add-card'], 'the add card is defined although pitstop-card was already there');
  assert.equal(early['pitstop-card'].name, 'OldCard', 'the card that was there first is left alone');
  assert.deepEqual(old.window.customCards.map((c) => c.type), ['pitstop-card', 'pitstop-add-card']);
}

// numbers: a decimal comma, spaces, nonsense
assert.equal(readNumber('38,4'), 38.4);
assert.equal(readNumber(' 38.4 '), 38.4);
assert.equal(readNumber('1 234'), 1234);
assert.equal(readNumber(''), null);
assert.equal(readNumber('   '), null);
assert.ok(Number.isNaN(readNumber('abc')));
assert.ok(Number.isNaN(readNumber('1,234.5')));
assert.ok(Number.isNaN(readNumber('1e5')));

// date from a datetime-local input
assert.equal(readWhen('2026-12-14T09:30'), '2026-12-14 09:30:00');
assert.equal(readWhen(''), null);

// odometer
assert.deepEqual(buildCall('odometer', { km: '52 340' }), { service: 'set_odometer', data: { km: 52340 } });
assert.equal(buildCall('odometer', { km: '' }).error, 'need_odo');
assert.equal(buildCall('odometer', { km: '0' }).error, 'need_odo');

// fill-up: empty optional fields are left out, "full" false is still sent, comma accepted
assert.deepEqual(buildCall('fill_up', { amount: '38,4', cost: '251.3', full: true, km: '', place: ' Orlen ', kind: 'fuel', when: '' }),
  { service: 'add_fill_up', data: { amount: 38.4, cost: 251.3, kind: 'fuel', full_tank: true, place: 'Orlen' } });
assert.equal(buildCall('fill_up', { amount: '10', full: false, kind: 'lpg' }).data.full_tank, false);
assert.equal(buildCall('fill_up', { amount: '10', full: false, kind: 'lpg' }).data.kind, 'lpg');
assert.equal(buildCall('fill_up', { amount: '', full: true }).error, 'need_amount');
assert.equal(buildCall('fill_up', { amount: '0', full: true }).error, 'need_amount');
assert.equal(buildCall('fill_up', { amount: '5', cost: '-3' }).error, 'need_number');
assert.equal(buildCall('fill_up', { amount: '5', cost: 'x' }).error, 'need_number');
assert.equal(buildCall('fill_up', { amount: '5', km: '-1' }).error, 'need_number');
assert.equal(buildCall('fill_up', { amount: '5', when: '2026-12-13T18:05' }).data.date, '2026-12-13 18:05:00');

// charge
const c = buildCall('charge', { amount: '24,6', cost: '29.8', batt_start: '30', batt_end: '80', km: '14700', when: '2026-12-13T20:00', place: '' });
assert.deepEqual(c, { service: 'add_charge', data: { amount: 24.6, cost: 29.8, odometer: 14700, battery_start: 30, battery_end: 80, start: '2026-12-13 20:00:00' } });
assert.equal(buildCall('charge', { amount: '5', batt_end: '120' }).error, 'bad_percent');
assert.equal(buildCall('charge', { amount: '5', batt_start: '-1' }).error, 'bad_percent');
assert.equal(buildCall('charge', { amount: '5', batt_start: '0' }).data.battery_start, 0, 'a battery of 0 % is a value, not empty');

// which tabs a vehicle gets
assert.deepEqual(tabsFor('petrol'), ['odometer', 'fill_up']);
assert.deepEqual(tabsFor('diesel'), ['odometer', 'fill_up']);
assert.deepEqual(tabsFor('lpg'), ['odometer', 'fill_up']);
assert.deepEqual(tabsFor('hybrid'), ['odometer', 'fill_up']);
assert.deepEqual(tabsFor('phev'), ['odometer', 'fill_up', 'charge']);
assert.deepEqual(tabsFor('electric'), ['odometer', 'charge']);
assert.deepEqual(tabsFor(''), ['odometer', 'fill_up', 'charge'], 'an unknown type gets everything rather than nothing');
assert.deepEqual(tabsFor(undefined), ['odometer', 'fill_up', 'charge']);

console.log('card-add ok');

// A connection that stopped answering (no network, or the account's Premium plan ended) makes every Pitstop entity "unavailable":
// the cards say so and dim, and they go back to normal by themselves when the entities answer again.
{
  const { isPaused } = P;
  const states = (m) => ({ states: Object.fromEntries(Object.entries(m).map(([id, state]) => [id, { state }])) });
  assert.equal(isPaused(states({ 'sensor.a': 'unavailable', 'sensor.b': 'unavailable' }), ['sensor.a', 'sensor.b']), true);
  assert.equal(isPaused(states({ 'sensor.a': 'unavailable', 'sensor.b': '41000' }), ['sensor.a', 'sensor.b']), false, 'one entity still answering is not a pause');
  assert.equal(isPaused(states({ 'sensor.a': '41000' }), ['sensor.a']), false);
  assert.equal(isPaused(states({}), []), false, 'no entities at all is not a pause (the card asks to pick a vehicle)');
  assert.equal(isPaused(states({}), [undefined]), false);
  assert.equal(isPaused(states({}), ['sensor.gone']), false, 'an entity Home Assistant does not know is not a pause');
}
