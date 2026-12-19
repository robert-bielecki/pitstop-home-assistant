/* Pitstop cards for Home Assistant. Served by the integration itself (no resource to add).
 * type: custom:pitstop-card      The vehicle: photo, status, battery, odometer, last drive.
 * type: custom:pitstop-add-card  A form to set the odometer or add a fill-up or a charge (needs a token that can write).
 * device: the vehicle (choose it in the card editor; an older `entity:` of the vehicle still works on the first card)
 * name: optional title
 */
const TEXT = {
  en: { paused: 'Paused. Pitstop cannot be reached, or the Premium plan of the account has ended. It resumes by itself.', charging: 'Charging', driving: 'Driving', parked: 'Parked', odometer: 'Odometer', drive: 'Last drive', charge: 'Last charge', battery: 'Battery', due: 'Due', nothing_due: 'Nothing due', average: 'Average', pick: 'Choose a Pitstop vehicle', device: 'Vehicle', name: 'Title (optional)', add_title: 'Add to Pitstop', tab_odometer: 'Odometer', tab_fill: 'Fill-up', tab_charge: 'Charge', litres: 'Litres', energy: 'Energy (kWh)', cost: 'Cost', fuel: 'Fuel', fuel_petrol: 'Petrol / diesel', fuel_lpg: 'LPG', full: 'Filled to full', batt_start: 'Battery at start (%)', batt_end: 'Battery at end (%)', odo_km: 'Odometer (km)', odo_opt: 'Odometer (km, optional)', place: 'Place (optional)', when: 'When (now if empty)', save: 'Save', saving: 'Saving…', saved: 'Saved in Pitstop', need_amount: 'Enter an amount above zero.', need_odo: 'Enter the odometer reading.', need_number: 'One of the numbers is not valid.', bad_percent: 'Battery must be between 0 and 100.', failed: 'Pitstop did not accept it.', read_only: 'This connection can only read. Make a new token with “Can write too” switched on in the Pitstop app and set the integration up again.' },
  pl: { paused: 'Wstrzymane. Brak połączenia z Pitstop albo plan Premium konta się skończył. Wznowi się samo.', charging: 'Ładowanie', driving: 'W drodze', parked: 'Zaparkowany', odometer: 'Przebieg', drive: 'Ostatnia jazda', charge: 'Ostatnie ładowanie', battery: 'Bateria', due: 'Do zrobienia', nothing_due: 'Nic do zrobienia', average: 'Średnie', pick: 'Wybierz pojazd z Pitstop', device: 'Pojazd', name: 'Tytuł (opcjonalnie)', add_title: 'Dodaj do Pitstop', tab_odometer: 'Przebieg', tab_fill: 'Tankowanie', tab_charge: 'Ładowanie', litres: 'Litry', energy: 'Energia (kWh)', cost: 'Koszt', fuel: 'Paliwo', fuel_petrol: 'Benzyna / diesel', fuel_lpg: 'LPG', full: 'Do pełna', batt_start: 'Bateria na początku (%)', batt_end: 'Bateria na końcu (%)', odo_km: 'Przebieg (km)', odo_opt: 'Przebieg (km, opcjonalnie)', place: 'Miejsce (opcjonalnie)', when: 'Kiedy (teraz, jeśli puste)', save: 'Zapisz', saving: 'Zapisuję…', saved: 'Zapisano w Pitstop', need_amount: 'Wpisz wartość większą od zera.', need_odo: 'Wpisz stan licznika.', need_number: 'Jedna z liczb jest nieprawidłowa.', bad_percent: 'Bateria musi mieścić się w zakresie 0–100.', failed: 'Pitstop tego nie przyjął.', read_only: 'To połączenie może tylko czytać. W aplikacji Pitstop utwórz nowy token z włączonym „Może też zapisywać” i skonfiguruj integrację ponownie.' },
  de: { paused: 'Pausiert. Pitstop ist nicht erreichbar oder das Premium-Abo des Kontos ist abgelaufen. Es läuft von selbst weiter.', charging: 'Lädt', driving: 'Unterwegs', parked: 'Geparkt', odometer: 'Kilometerstand', drive: 'Letzte Fahrt', charge: 'Letztes Laden', battery: 'Akku', due: 'Fällig', nothing_due: 'Nichts fällig', average: 'Durchschnitt', pick: 'Pitstop-Fahrzeug wählen', device: 'Fahrzeug', name: 'Titel (optional)', add_title: 'Zu Pitstop hinzufügen', tab_odometer: 'Kilometerstand', tab_fill: 'Tanken', tab_charge: 'Laden', litres: 'Liter', energy: 'Energie (kWh)', cost: 'Kosten', fuel: 'Kraftstoff', fuel_petrol: 'Benzin / Diesel', fuel_lpg: 'LPG', full: 'Vollgetankt', batt_start: 'Akku am Anfang (%)', batt_end: 'Akku am Ende (%)', odo_km: 'Kilometerstand (km)', odo_opt: 'Kilometerstand (km, optional)', place: 'Ort (optional)', when: 'Wann (jetzt, wenn leer)', save: 'Speichern', saving: 'Speichere…', saved: 'In Pitstop gespeichert', need_amount: 'Gib einen Wert über null ein.', need_odo: 'Gib den Kilometerstand ein.', need_number: 'Eine der Zahlen ist ungültig.', bad_percent: 'Der Akku muss zwischen 0 und 100 liegen.', failed: 'Pitstop hat es nicht angenommen.', read_only: 'Diese Verbindung kann nur lesen. Erstelle in der Pitstop-App ein neues Token mit „Darf auch schreiben“ und richte die Integration neu ein.' },
  fr: { paused: 'En pause. Pitstop est injoignable ou l’abonnement Premium du compte est terminé. Cela reprend tout seul.', charging: 'En charge', driving: 'En route', parked: 'Stationné', odometer: 'Kilométrage', drive: 'Dernier trajet', charge: 'Dernière charge', battery: 'Batterie', due: 'À faire', nothing_due: 'Rien à faire', average: 'Moyenne', pick: 'Choisissez un véhicule Pitstop', device: 'Véhicule', name: 'Titre (facultatif)', add_title: 'Ajouter à Pitstop', tab_odometer: 'Kilométrage', tab_fill: 'Plein', tab_charge: 'Charge', litres: 'Litres', energy: 'Énergie (kWh)', cost: 'Coût', fuel: 'Carburant', fuel_petrol: 'Essence / diesel', fuel_lpg: 'GPL', full: 'Plein fait', batt_start: 'Batterie au début (%)', batt_end: 'Batterie à la fin (%)', odo_km: 'Kilométrage (km)', odo_opt: 'Kilométrage (km, facultatif)', place: 'Lieu (facultatif)', when: 'Quand (maintenant si vide)', save: 'Enregistrer', saving: 'Enregistrement…', saved: 'Enregistré dans Pitstop', need_amount: 'Saisissez une valeur supérieure à zéro.', need_odo: 'Saisissez le kilométrage.', need_number: 'Un des nombres n’est pas valide.', bad_percent: 'La batterie doit être entre 0 et 100.', failed: 'Pitstop ne l’a pas accepté.', read_only: 'Cette connexion ne peut que lire. Créez dans l’app Pitstop un nouveau jeton avec « Peut aussi écrire » activé, puis reconfigurez l’intégration.' },
  es: { paused: 'En pausa. No se puede conectar con Pitstop o el plan Premium de la cuenta ha terminado. Se reanuda solo.', charging: 'Cargando', driving: 'En marcha', parked: 'Aparcado', odometer: 'Kilometraje', drive: 'Último trayecto', charge: 'Última carga', battery: 'Batería', due: 'Pendiente', nothing_due: 'Nada pendiente', average: 'Media', pick: 'Elige un vehículo de Pitstop', device: 'Vehículo', name: 'Título (opcional)', add_title: 'Añadir a Pitstop', tab_odometer: 'Kilometraje', tab_fill: 'Repostaje', tab_charge: 'Carga', litres: 'Litros', energy: 'Energía (kWh)', cost: 'Coste', fuel: 'Combustible', fuel_petrol: 'Gasolina / diésel', fuel_lpg: 'GLP', full: 'Lleno', batt_start: 'Batería al inicio (%)', batt_end: 'Batería al final (%)', odo_km: 'Kilometraje (km)', odo_opt: 'Kilometraje (km, opcional)', place: 'Lugar (opcional)', when: 'Cuándo (ahora si está vacío)', save: 'Guardar', saving: 'Guardando…', saved: 'Guardado en Pitstop', need_amount: 'Introduce un valor mayor que cero.', need_odo: 'Introduce el kilometraje.', need_number: 'Uno de los números no es válido.', bad_percent: 'La batería debe estar entre 0 y 100.', failed: 'Pitstop no lo aceptó.', read_only: 'Esta conexión solo puede leer. Crea en la app Pitstop un token nuevo con «También puede escribir» activado y configura la integración de nuevo.' },
};

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const ICON = {
  bolt: 'M13 2 4 14h6l-1 8 9-12h-6z',
  car: 'M5 11l1.5-4.5A2 2 0 0 1 8.4 5h7.2a2 2 0 0 1 1.9 1.5L19 11m-14 0h14a1 1 0 0 1 1 1v5h-2a2 2 0 0 1-4 0h-4a2 2 0 0 1-4 0H4v-5a1 1 0 0 1 1-1z',
  road: 'M6 21 9 3m9 18L15 3M12 6v3m0 3v3',
  plug: 'M9 2v5m6-5v5M6 7h12v4a6 6 0 0 1-12 0zm6 10v5',
  bell: 'M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9m4 13a2 2 0 0 0 4 0',
  gauge: 'M12 14l4-4M3.5 17a9 9 0 1 1 17 0',
  plus: 'M12 5v14M5 12h14',
};
const icon = (n, size = 16) => `<svg viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="${ICON[n]}"/></svg>`;

/** True when the connection has stopped answering: every Pitstop entity of the vehicle is "unavailable" (no network, or the account's Premium plan has ended; it resumes by itself). */
const isPaused = (h, ids) => {
  const list = ids.filter(Boolean);
  return list.length > 0 && list.every((id) => h.states[id]?.state === 'unavailable');
};

class PitstopCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement('pitstop-card-editor');
  }
  static getStubConfig(hass) {
    const id = Object.keys(hass?.entities || {}).find((e) => hass.entities[e].platform === 'pitstop');
    return { device: (id && hass.entities[id].device_id) || '' };
  }
  setConfig(config) {
    this._config = { ...config };
    this._sig = null;
    this._draw();
  }
  set hass(hass) {
    this._hass = hass;
    this._draw();
  }
  getCardSize() {
    return 4;
  }
  // Sections dashboards: the card fills the size it is given (the photo takes what the numbers leave).
  getGridOptions() {
    return { columns: 12, rows: 4, min_columns: 6, min_rows: 4 };
  }

  get _t() {
    const lang = (this._hass?.language || 'en').toLowerCase();
    return TEXT[lang] || TEXT[lang.split('-')[0]] || TEXT.en;
  }

  /** The entities of the same vehicle (device), by what they are for. Falls back to the one entity given. */
  _find() {
    const h = this._hass;
    const ents = h.entities || {};
    const start = this._config.entity;
    // The vehicle is a device; an older card that names one of its entities still works.
    const dev = this._config.device || ents[start]?.device_id;
    const by = {};
    for (const [id, e] of Object.entries(ents)) {
      if (e.platform === 'pitstop' && (dev ? e.device_id === dev : id === start)) by[e.translation_key || id] = id;
    }
    return { by, device: dev ? h.devices?.[dev] : null };
  }

  _draw() {
    if (!this._config) return;
    if (!this.shadowRoot) {
      this.attachShadow({ mode: 'open' });
      // A number, the battery bar or the status chip opens Home Assistant's own history graph of that entity.
      const open = (e) => {
        const el = e.target.closest?.('[data-e]');
        if (!el || (e.type === 'keydown' && e.key !== 'Enter' && e.key !== ' ')) return;
        e.preventDefault();
        this.dispatchEvent(new CustomEvent('hass-more-info', { detail: { entityId: el.dataset.e }, bubbles: true, composed: true }));
      };
      this.shadowRoot.addEventListener('click', open);
      this.shadowRoot.addEventListener('keydown', open);
    }
    const h = this._hass;
    const t = this._t;
    if (!h) return;
    const known = this._config.device ? Object.values(h.entities || {}).some((e) => e.device_id === this._config.device && e.platform === 'pitstop') : !!(this._config.entity && h.states[this._config.entity]);
    if (!known) {
      const sig = 'pick';
      if (this._sig !== sig) {
        this._sig = sig;
        this.shadowRoot.innerHTML = `<style>${CSS}</style><ha-card><div class="pick">${esc(t.pick)}</div></ha-card>`;
      }
      return;
    }
    const { by, device } = this._find();
    const st = (k) => (by[k] ? h.states[by[k]] : undefined);
    const num = (k) => {
      const s = st(k);
      const n = s ? parseFloat(s.state) : NaN;
      return Number.isFinite(n) ? n : null;
    };
    const unit = (k) => st(k)?.attributes?.unit_of_measurement || '';
    const fmt = (n, d = 0) => new Intl.NumberFormat(h.language || undefined, { maximumFractionDigits: d, minimumFractionDigits: 0 }).format(n);
    const withUnit = (k, d = 0) => (num(k) == null ? null : `${fmt(num(k), d)} <small>${esc(unit(k))}</small>`);

    const odoKey = num('ev_odometer') != null ? 'ev_odometer' : 'odometer';
    const battery = num('ev_battery');
    const kw = num('ev_charging_power');
    const charging = st('ev_charging')?.state === 'on';
    const driving = st('ev_driving')?.state === 'on';
    const hasEv = !!(st('ev_charging') || st('ev_driving') || battery != null);
    const photo = Object.values(by).map((id) => h.states[id]).find((s) => s?.entity_id.startsWith('image.'));
    const pic = photo?.attributes?.entity_picture;
    const picUrl = pic ? (h.hassUrl ? h.hassUrl(pic) : pic) : null;
    const odoAttr = st('odometer')?.attributes || {};
    const title = this._config.name || device?.name_by_user || device?.name || odoAttr.friendly_name?.replace(/ Odometer$/i, '') || '';
    const plate = odoAttr.plate;
    const due = num('reminders_due') || 0;

    let status = '';
    if (hasEv) {
      const chipKey = charging ? 'ev_charging' : driving ? 'ev_driving' : 'ev_charging';
      const chipAttr = by[chipKey] ? ` data-e="${esc(by[chipKey])}" role="button" tabindex="0"` : '';
      status = charging
        ? `<span class="chip on"${chipAttr}>${icon('bolt', 14)}${esc(t.charging)}${kw ? ` · ${fmt(kw, 1)} kW` : ''}</span>`
        : driving
          ? `<span class="chip drive"${chipAttr}>${icon('road', 14)}${esc(t.driving)}</span>`
          : `<span class="chip"${chipAttr}>${icon('car', 14)}${esc(t.parked)}</span>`;
    }
    const avgKey = ['avg_electric', 'avg_fuel', 'avg_lpg'].find((k) => num(k) != null);

    const tiles = [];
    const tile = (key, cls = '', tip = '') => `<div class="tile${cls}"${tip ? ` title="${esc(tip)}"` : ''}${by[key] ? ` data-e="${esc(by[key])}" role="button" tabindex="0"` : ''}>`;
    tiles.push(`${tile(odoKey)}${icon('gauge')}<div><b>${withUnit(odoKey, 0) ?? '—'}</b><span>${esc(t.odometer)}</span></div></div>`);
    if (num('ev_last_drive_distance') != null) {
      const per = num('ev_last_drive_consumption');
      tiles.push(`${tile('ev_last_drive_distance', '', per != null ? `${fmt(per, 1)} ${unit('ev_last_drive_consumption')}` : '')}${icon('road')}<div><b>${withUnit('ev_last_drive_distance', 1)}</b><span>${esc(t.drive)}</span></div></div>`);
    } else if (avgKey) {
      tiles.push(`${tile(avgKey)}${icon('road')}<div><b>${withUnit(avgKey, 1)}</b><span>${esc(t.average)}</span></div></div>`);
    }
    if (num('ev_last_charge_energy') != null) tiles.push(`${tile('ev_last_charge_energy')}${icon('plug')}<div><b>${withUnit('ev_last_charge_energy', 1)}</b><span>${esc(t.charge)}</span></div></div>`);
    tiles.push(`${tile('reminders_due', due ? ' warn' : '')}${icon('bell')}<div><b>${due ? esc(String(due)) : '✓'}</b><span>${esc(due ? t.due : t.nothing_due)}</span></div></div>`);

    const bar = battery != null
      ? `<div class="battery"${by.ev_battery ? ` data-e="${esc(by.ev_battery)}" role="button" tabindex="0"` : ''} title="${esc(t.battery)}"><span class="bat"><i class="${charging ? 'on' : battery <= 15 ? 'low' : ''}" style="width:${Math.max(4, Math.min(100, battery))}%"></i></span><b class="${battery <= 15 && !charging ? 'low' : ''}">${fmt(battery, 0)}%</b></div>`
      : '';

    const paused = isPaused(h, Object.values(by));
    const sig = JSON.stringify([title, plate, picUrl, status, bar, tiles, this._hass.language, paused]);
    if (sig === this._sig) return;
    this._sig = sig;
    const hero = picUrl ? `<img src="${esc(picUrl)}" alt="">` : `<div class="noimg">${icon('car', 40)}</div>`;
    this.shadowRoot.innerHTML = `<style>${CSS}</style><ha-card${paused ? ' class="off"' : ''}>
      <div class="top">
        <div class="info">
          <div class="name">${esc(title)}</div>
          ${bar}
          <div class="meta">${status}${plate ? `<span class="plate">${esc(plate)}</span>` : ''}</div>
        </div>
        <div class="photo">${hero}</div>
      </div>
      <div class="tiles">${tiles.join('')}</div>
      ${paused ? `<div class="paused" role="status">${esc(t.paused)}</div>` : ''}
    </ha-card>`;
  }
}

const CSS = `
  :host { display: block; height: 100%; }
  ha-card { overflow: hidden; height: 100%; display: flex; flex-direction: column; container-type: inline-size; }
  .pick { padding: 24px; text-align: center; color: var(--secondary-text-color); }
  ha-card.off .top, ha-card.off .tiles { opacity: 0.45; }
  .paused { margin: -4px 14px 14px; font-size: 0.85rem; line-height: 1.35; color: var(--warning-color, #b26a00); }
  .top { flex: 1 1 auto; min-height: 0; display: grid; grid-template-columns: minmax(0, 1fr) 46%; gap: 12px; padding: 14px 14px 10px; }
  .info { display: flex; flex-direction: column; justify-content: center; gap: 8px; min-width: 0; }
  .name { font-size: 1.15rem; font-weight: 600; line-height: 1.2; color: var(--primary-text-color); overflow-wrap: anywhere; }
  .battery { display: flex; align-items: center; gap: 8px; }
  .battery b { font-size: 1rem; color: var(--primary-text-color); }
  .battery b.low { color: #e03e3e; }
  .bat { position: relative; width: 56px; height: 18px; border-radius: 4px; background: var(--divider-color, rgba(127,127,127,.3)); overflow: hidden; flex: none; }
  .bat i { position: absolute; left: 0; top: 0; bottom: 0; border-radius: 3px; background: var(--primary-color, #03a9f4); transition: width .6s; }
  .bat i.on { background: #1f9d55; animation: pulse 2s ease-in-out infinite; }
  .bat i.low { background: #e03e3e; }
  @keyframes pulse { 50% { opacity: .6; } }
  .meta { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 8px; }
  .plate { font-size: .72rem; letter-spacing: .08em; padding: 1px 6px; border: 1px solid var(--divider-color, rgba(127,127,127,.5)); border-radius: 4px; color: var(--secondary-text-color); }
  .chip { display: inline-flex; align-items: center; gap: 4px; padding: 2px 8px; border-radius: 999px; font-size: .75rem; font-weight: 500; white-space: nowrap; background: var(--secondary-background-color); color: var(--secondary-text-color); }
  .chip.on { background: #1f9d55; color: #fff; }
  .chip.drive { background: var(--primary-color, #03a9f4); color: #fff; }
  .photo { position: relative; align-self: center; aspect-ratio: 3 / 2; min-height: 0; border-radius: 10px; overflow: hidden; background: var(--secondary-background-color); }
  .photo img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; display: block; }
  .noimg { height: 100%; display: flex; align-items: center; justify-content: center; color: var(--secondary-text-color); opacity: .5; }
  .tiles { flex: none; display: flex; flex-wrap: wrap; gap: 1px; margin: 0 14px 14px; border-radius: 10px; overflow: hidden; background: var(--divider-color, rgba(127,127,127,.3)); }
  .tile { box-sizing: border-box; flex: 1 1 64px; display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 8px 4px; text-align: center; color: var(--secondary-text-color); background: var(--ha-card-background, var(--card-background-color, #1c1c1c)); min-width: 0; }
  .tile > div { display: flex; flex-direction: column; align-items: center; min-width: 0; }
  .tile b { font-size: .95rem; font-weight: 600; color: var(--primary-text-color); }
  .tile b small { font-size: .7rem; font-weight: 400; color: var(--secondary-text-color); }
  .tile span { font-size: .7rem; line-height: 1.2; }
  .tile.warn { color: var(--warning-color, #ff9800); }
  .tile.warn b { color: inherit; }
  [data-e] { cursor: pointer; }
  .tile[data-e]:hover b, .battery[data-e]:hover b { color: var(--primary-color, #03a9f4); }
  @container (max-width: 300px) { .top { grid-template-columns: minmax(0, 1fr) 40%; } }
`;

/** The Pitstop vehicle entities of one device by what they are for (the same lookup both cards use). */
function pitstopEntities(hass, config) {
  const ents = hass?.entities || {};
  const dev = config.device || ents[config.entity]?.device_id;
  const by = {};
  for (const [id, e] of Object.entries(ents)) {
    if (e.platform === 'pitstop' && (dev ? e.device_id === dev : id === config.entity)) by[e.translation_key || id] = id;
  }
  return { by, device: dev ? hass.devices?.[dev] : null };
}

/** A number typed by a person: a comma is a decimal point for half of Europe. Empty is null, nonsense is NaN. */
function readNumber(raw) {
  const v = String(raw ?? '').trim().replace(/\s/g, '').replace(',', '.');
  if (v === '') return null;
  return /^-?\d*\.?\d+$/.test(v) || /^-?\d+\.$/.test(v) ? parseFloat(v) : NaN;
}

/** The value of a datetime-local input ("2026-12-14T09:30") as Home Assistant wants it ("2026-12-14 09:30:00"). */
function readWhen(raw) {
  const v = String(raw ?? '').trim();
  if (!v) return null;
  return v.replace('T', ' ') + (v.length === 16 ? ':00' : '');
}

/** What a filled-in form becomes: the service and its data, or the key of the message to show. Pure, so it can be tested. */
function buildCall(tab, f) {
  const num = (k) => readNumber(f[k]);
  const text = (k) => (String(f[k] ?? '').trim() || null);
  const keep = (o) => Object.fromEntries(Object.entries(o).filter(([, v]) => v !== null && v !== undefined));
  const n = { amount: num('amount'), cost: num('cost'), km: num('km'), bs: num('batt_start'), be: num('batt_end') };
  if (Object.values(n).some((x) => Number.isNaN(x))) return { error: 'need_number' };
  if (tab === 'odometer') {
    if (n.km === null || n.km <= 0) return { error: 'need_odo' };
    return { service: 'set_odometer', data: { km: n.km } };
  }
  if (n.amount === null || n.amount <= 0) return { error: 'need_amount' };
  if (n.cost !== null && n.cost < 0) return { error: 'need_number' };
  if (n.km !== null && n.km <= 0) return { error: 'need_number' };
  if (tab === 'fill_up') {
    return { service: 'add_fill_up', data: keep({ amount: n.amount, cost: n.cost, kind: f.kind === 'lpg' ? 'lpg' : 'fuel', full_tank: !!f.full, odometer: n.km, date: readWhen(f.when), place: text('place') }) };
  }
  for (const b of [n.bs, n.be]) if (b !== null && (b < 0 || b > 100)) return { error: 'bad_percent' };
  return { service: 'add_charge', data: keep({ amount: n.amount, cost: n.cost, odometer: n.km, battery_start: n.bs, battery_end: n.be, start: readWhen(f.when), place: text('place') }) };
}

/** Which tabs a vehicle gets, from its fuel type. A vehicle with no known type gets all three rather than none. */
function tabsFor(fuelType) {
  const ft = String(fuelType || '').toLowerCase();
  const tabs = ['odometer'];
  if (ft !== 'electric') tabs.push('fill_up');
  if (ft === 'electric' || ft === 'phev' || !ft) tabs.push('charge');
  return tabs;
}

class PitstopAddCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement('pitstop-card-editor');
  }
  static getStubConfig(hass) {
    return PitstopCard.getStubConfig(hass);
  }
  setConfig(config) {
    this._config = { ...config };
    this._sig = null;
    this._draw();
  }
  set hass(hass) {
    this._hass = hass;
    this._draw();
  }
  getCardSize() {
    return 4;
  }
  getGridOptions() {
    return { columns: 12, rows: 5, min_columns: 6, min_rows: 4 };
  }
  get _t() {
    const lang = (this._hass?.language || 'en').toLowerCase();
    return TEXT[lang] || TEXT[lang.split('-')[0]] || TEXT.en;
  }

  _draw() {
    if (!this._config || !this._hass) return;
    const h = this._hass;
    const t = this._t;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    const { by, device } = pitstopEntities(h, this._config);
    const known = Object.keys(by).length > 0;
    const writer = by.odometer_set;
    const odo = by.odometer || by.ev_odometer;
    const fuelType = odo ? h.states[odo]?.attributes?.fuel_type : '';
    const tabs = tabsFor(fuelType);
    const title = this._config.name || device?.name_by_user || device?.name || t.add_title;
    // Only what changes the shape of the form redraws it: typing must never be wiped by a state update.
    const paused = known && isPaused(h, Object.values(by));
    const sig = JSON.stringify([known, !!writer, tabs, title, h.language, fuelType, paused]);
    if (sig === this._sig) return;
    this._sig = sig;
    this._target = writer || Object.values(by)[0] || null;
    if (!tabs.includes(this._tab)) this._tab = tabs[0];
    this._tabs = tabs;
    this._odo = odo;
    if (!known) {
      this.shadowRoot.innerHTML = `<style>${ADD_CSS}</style><ha-card><div class="note">${esc(t.pick)}</div></ha-card>`;
      return;
    }
    if (paused) {
      this.shadowRoot.innerHTML = `<style>${ADD_CSS}</style><ha-card><div class="head">${icon('plus', 18)}<span>${esc(title)}</span></div><div class="note" role="status">${esc(t.paused)}</div></ha-card>`;
      return;
    }
    if (!writer) {
      this.shadowRoot.innerHTML = `<style>${ADD_CSS}</style><ha-card><div class="head">${icon('plus', 18)}<span>${esc(title)}</span></div><div class="note">${esc(t.read_only)}</div></ha-card>`;
      return;
    }
    this._build(title);
  }

  _build(title) {
    const t = this._t;
    const label = { odometer: t.tab_odometer, fill_up: t.tab_fill, charge: t.tab_charge };
    this.shadowRoot.innerHTML = `<style>${ADD_CSS}</style><ha-card>
      <div class="head">${icon('plus', 18)}<span>${esc(title)}</span></div>
      <div class="seg" role="tablist">${this._tabs.map((k) => `<button type="button" role="tab" data-tab="${k}" aria-selected="${k === this._tab}">${esc(label[k])}</button>`).join('')}</div>
      <form novalidate><div class="grid"></div>
        <button class="save" type="submit">${esc(t.save)}</button>
        <div class="status" role="status" aria-live="polite"></div>
      </form></ha-card>`;
    const root = this.shadowRoot;
    root.querySelectorAll('[data-tab]').forEach((b) => b.addEventListener('click', () => {
      this._tab = b.dataset.tab;
      this._ref = null;
      root.querySelectorAll('[data-tab]').forEach((x) => x.setAttribute('aria-selected', String(x === b)));
      this._fields();
    }));
    root.querySelector('form').addEventListener('submit', (e) => {
      e.preventDefault();
      this._submit();
    });
    this._fields();
  }

  /** The inputs of the open tab. They are made once per tab change, not on every state update. */
  _fields() {
    const t = this._t;
    const f = (name, label, attrs = '') => `<label><span>${esc(label)}</span><input name="${name}" ${attrs}></label>`;
    const dec = 'type="text" inputmode="decimal" autocomplete="off"';
    const when = f('when', t.when, 'type="datetime-local"');
    const place = f('place', t.place, 'type="text" autocomplete="off"');
    let html = '';
    if (this._tab === 'odometer') {
      const cur = this._odo ? parseFloat(this._hass.states[this._odo]?.state) : NaN;
      html = f('km', t.odo_km, `${dec} value="${Number.isFinite(cur) ? Math.round(cur) : ''}"`);
    } else if (this._tab === 'fill_up') {
      const lpg = String(this._hass.states[this._odo]?.attributes?.fuel_type || '').toLowerCase() === 'lpg';
      html = f('amount', t.litres, dec) + f('cost', t.cost, dec)
        + (lpg ? `<label><span>${esc(t.fuel)}</span><select name="kind"><option value="fuel">${esc(t.fuel_petrol)}</option><option value="lpg">${esc(t.fuel_lpg)}</option></select></label>` : '')
        + f('km', t.odo_opt, dec) + when + place
        + `<label class="check"><input name="full" type="checkbox" checked><span>${esc(t.full)}</span></label>`;
    } else {
      html = f('amount', t.energy, dec) + f('cost', t.cost, dec) + f('batt_start', t.batt_start, dec) + f('batt_end', t.batt_end, dec) + f('km', t.odo_opt, dec) + when + place;
    }
    this.shadowRoot.querySelector('.grid').innerHTML = html;
    this._status('');
  }

  _values() {
    const out = {};
    this.shadowRoot.querySelectorAll('.grid [name]').forEach((el) => {
      out[el.name] = el.type === 'checkbox' ? el.checked : el.value;
    });
    return out;
  }

  _status(msg, kind = '') {
    const el = this.shadowRoot.querySelector('.status');
    if (!el) return;
    el.textContent = msg;
    el.className = `status ${kind}`;
  }

  async _submit() {
    if (this._busy) return;
    const t = this._t;
    const built = buildCall(this._tab, this._values());
    if (built.error) return this._status(t[built.error], 'err');
    const btn = this.shadowRoot.querySelector('.save');
    this._busy = true;
    btn.disabled = true;
    btn.textContent = t.saving;
    this._status('');
    // The same reference for every retry of one form, so a second tap after a bad connection adds it once.
    if (built.service !== 'set_odometer' && !this._ref) this._ref = `ha-card-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`;
    const data = { entity_id: [this._target], ...built.data, ...(built.service === 'set_odometer' ? {} : { ref: this._ref }) };
    try {
      await this._hass.callService('pitstop', built.service, data);
      this._ref = null;
      this._fields();
      this._status(t.saved, 'ok');
    } catch (err) {
      this._status(err?.message || t.failed, 'err');
    } finally {
      this._busy = false;
      btn.disabled = false;
      btn.textContent = t.save;
    }
  }
}

const ADD_CSS = `
  :host { display: block; }
  ha-card { display: block; padding: 14px; }
  .head { display: flex; align-items: center; gap: 8px; font-size: 1.1rem; font-weight: 600; color: var(--primary-text-color); margin-bottom: 12px; }
  .note { padding: 8px 2px; color: var(--secondary-text-color); line-height: 1.4; }
  .seg { display: flex; gap: 1px; border-radius: 10px; overflow: hidden; background: var(--divider-color, rgba(127,127,127,.3)); margin-bottom: 12px; }
  .seg button { flex: 1 1 0; min-width: 0; padding: 9px 4px; border: 0; font: inherit; font-size: .85rem; cursor: pointer; color: var(--secondary-text-color); background: var(--ha-card-background, var(--card-background-color, #1c1c1c)); }
  .seg button[aria-selected="true"] { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); font-weight: 600; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px 12px; }
  label { display: flex; flex-direction: column; gap: 4px; min-width: 0; }
  label span { font-size: .75rem; color: var(--secondary-text-color); }
  input[type="text"], input[type="datetime-local"], select { box-sizing: border-box; width: 100%; padding: 9px 10px; font: inherit; font-size: 1rem; color: var(--primary-text-color); background: var(--secondary-background-color, rgba(127,127,127,.12)); border: 1px solid var(--divider-color, rgba(127,127,127,.4)); border-radius: 8px; }
  input:focus, select:focus { outline: 2px solid var(--primary-color, #03a9f4); outline-offset: -1px; }
  label.check { flex-direction: row; align-items: center; gap: 8px; align-self: end; padding: 9px 0; }
  label.check span { font-size: .95rem; color: var(--primary-text-color); }
  .save { width: 100%; margin-top: 14px; padding: 11px; border: 0; border-radius: 10px; font: inherit; font-weight: 600; cursor: pointer; color: var(--text-primary-color, #fff); background: var(--primary-color, #03a9f4); }
  .save:disabled { opacity: .6; cursor: default; }
  .status { min-height: 1.3em; margin-top: 8px; font-size: .9rem; line-height: 1.3; }
  .status.ok { color: #1f9d55; }
  .status.err { color: #e03e3e; }
`;

class PitstopCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = config;
    this._draw();
  }
  set hass(hass) {
    this._hass = hass;
    this._draw();
  }
  _draw() {
    if (!this._hass || !this._config) return;
    const t = TEXT[(this._hass.language || 'en').split('-')[0]] || TEXT.en;
    if (!this._form) {
      this._form = document.createElement('ha-form');
      this._form.addEventListener('value-changed', (e) => {
        this.dispatchEvent(new CustomEvent('config-changed', { detail: { config: e.detail.value }, bubbles: true, composed: true }));
      });
      this.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._form.data = this._config;
    this._form.schema = [
      { name: 'device', required: true, selector: { device: { integration: 'pitstop' } } },
      { name: 'name', selector: { text: {} } },
    ];
    this._form.computeLabel = (s) => (s.name === 'device' ? t.device : t.name);
  }
}

// Each element is defined on its own. One guard around all of them meant that an older copy of this file (a leftover dashboard resource,
// a cached copy) that had already defined `pitstop-card` made this one skip `pitstop-add-card` too: "Custom element doesn't exist".
const defineOnce = (name, cls) => {
  if (!customElements.get(name)) customElements.define(name, cls);
};
defineOnce('pitstop-card', PitstopCard);
defineOnce('pitstop-card-editor', PitstopCardEditor);
defineOnce('pitstop-add-card', PitstopAddCard);
window.customCards = window.customCards || [];
const listCard = (card) => {
  if (!window.customCards.some((c) => c.type === card.type)) window.customCards.push(card);
};
listCard({ type: 'pitstop-card', name: 'Pitstop vehicle', description: 'Photo, status, battery, odometer and last drive of a Pitstop vehicle.', preview: false });
listCard({ type: 'pitstop-add-card', name: 'Pitstop: add entry', description: 'Set the odometer or add a fill-up or a charge to a Pitstop vehicle (needs a token that can write).', preview: false });
window.__pitstop = { buildCall, readNumber, readWhen, tabsFor, isPaused };
