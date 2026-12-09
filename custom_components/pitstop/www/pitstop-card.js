/* Pitstop vehicle card for Home Assistant. Served by the integration itself (no resource to add).
 * type: custom:pitstop-card
 * device: the vehicle (choose it in the card editor; an older `entity:` of the vehicle still works)
 * name: optional title
 */
const TEXT = {
  en: { charging: 'Charging', driving: 'Driving', parked: 'Parked', odometer: 'Odometer', drive: 'Last drive', charge: 'Last charge', battery: 'Battery', due: 'Due', nothing_due: 'Nothing due', average: 'Average', pick: 'Choose a Pitstop vehicle', device: 'Vehicle', name: 'Title (optional)' },
  pl: { charging: 'Ładowanie', driving: 'W drodze', parked: 'Zaparkowany', odometer: 'Przebieg', drive: 'Ostatnia jazda', charge: 'Ostatnie ładowanie', battery: 'Bateria', due: 'Do zrobienia', nothing_due: 'Nic do zrobienia', average: 'Średnie', pick: 'Wybierz pojazd z Pitstop', device: 'Pojazd', name: 'Tytuł (opcjonalnie)' },
  de: { charging: 'Lädt', driving: 'Unterwegs', parked: 'Geparkt', odometer: 'Kilometerstand', drive: 'Letzte Fahrt', charge: 'Letztes Laden', battery: 'Akku', due: 'Fällig', nothing_due: 'Nichts fällig', average: 'Durchschnitt', pick: 'Pitstop-Fahrzeug wählen', device: 'Fahrzeug', name: 'Titel (optional)' },
  fr: { charging: 'En charge', driving: 'En route', parked: 'Stationné', odometer: 'Kilométrage', drive: 'Dernier trajet', charge: 'Dernière charge', battery: 'Batterie', due: 'À faire', nothing_due: 'Rien à faire', average: 'Moyenne', pick: 'Choisissez un véhicule Pitstop', device: 'Véhicule', name: 'Titre (facultatif)' },
  es: { charging: 'Cargando', driving: 'En marcha', parked: 'Aparcado', odometer: 'Kilometraje', drive: 'Último trayecto', charge: 'Última carga', battery: 'Batería', due: 'Pendiente', nothing_due: 'Nada pendiente', average: 'Media', pick: 'Elige un vehículo de Pitstop', device: 'Vehículo', name: 'Título (opcional)' },
};

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const ICON = {
  bolt: 'M13 2 4 14h6l-1 8 9-12h-6z',
  car: 'M5 11l1.5-4.5A2 2 0 0 1 8.4 5h7.2a2 2 0 0 1 1.9 1.5L19 11m-14 0h14a1 1 0 0 1 1 1v5h-2a2 2 0 0 1-4 0h-4a2 2 0 0 1-4 0H4v-5a1 1 0 0 1 1-1z',
  road: 'M6 21 9 3m9 18L15 3M12 6v3m0 3v3',
  plug: 'M9 2v5m6-5v5M6 7h12v4a6 6 0 0 1-12 0zm6 10v5',
  bell: 'M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9m4 13a2 2 0 0 0 4 0',
  gauge: 'M12 14l4-4M3.5 17a9 9 0 1 1 17 0',
};
const icon = (n, size = 16) => `<svg viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="${ICON[n]}"/></svg>`;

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

    const sig = JSON.stringify([title, plate, picUrl, status, bar, tiles, this._hass.language]);
    if (sig === this._sig) return;
    this._sig = sig;
    const hero = picUrl ? `<img src="${esc(picUrl)}" alt="">` : `<div class="noimg">${icon('car', 40)}</div>`;
    this.shadowRoot.innerHTML = `<style>${CSS}</style><ha-card>
      <div class="top">
        <div class="info">
          <div class="name">${esc(title)}</div>
          ${bar}
          <div class="meta">${status}${plate ? `<span class="plate">${esc(plate)}</span>` : ''}</div>
        </div>
        <div class="photo">${hero}</div>
      </div>
      <div class="tiles">${tiles.join('')}</div>
    </ha-card>`;
  }
}

const CSS = `
  :host { display: block; height: 100%; }
  ha-card { overflow: hidden; height: 100%; display: flex; flex-direction: column; container-type: inline-size; }
  .pick { padding: 24px; text-align: center; color: var(--secondary-text-color); }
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

if (!customElements.get('pitstop-card')) {
  customElements.define('pitstop-card', PitstopCard);
  customElements.define('pitstop-card-editor', PitstopCardEditor);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: 'pitstop-card', name: 'Pitstop vehicle', description: 'Photo, status, battery, odometer and last drive of a Pitstop vehicle.', preview: false });
}
