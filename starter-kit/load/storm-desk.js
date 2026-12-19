// Storm Desk load test for k6 (https://k6.io, free and open source).
// The judges run the same script. It calls the staff API directly, never the screens.
//
// 1. Reset and send the storm (as the supervisor):
//      POST /api/ops/reset
//      POST /api/ops/disruptions   with the flight_ids from data/storm.json
//    Wait until GET /api/ops/summary shows stage1_finished_at.
//
// 2. Agent mix (50 agents for 2 minutes: read PNRs, confirm some option 1):
//      k6 run -e BASE_URL=http://localhost:8080 -e AGENT_USER=... -e AGENT_PASS=... -e SCENARIO=mix load/storm-desk.js
//
// 3. Last-seat race (many agents select the same nearly full flight for different PNRs at once):
//      k6 run -e BASE_URL=http://localhost:8080 -e AGENT_USER=... -e AGENT_PASS=... -e SCENARIO=race load/storm-desk.js
//
// Options (all optional):
//   DATA_DIR=../data     folder with bookings.csv and storm.json, relative to this script
//   VUS=50 DURATION=2m   agent mix size and length
//   RACERS=60            agents in the race
//   SAMPLE=1500          affected PNRs that the race reads to find a nearly full flight
//
// The race changes bookings. Reset and send the storm again before you repeat it.

import http from 'k6/http';
import { check, sleep, fail } from 'k6';
import { SharedArray } from 'k6/data';
import { Counter } from 'k6/metrics';
import exec from 'k6/execution';

const BASE_URL = (__ENV.BASE_URL || 'http://localhost:8080').replace(/\/$/, '');
const SCENARIO = __ENV.SCENARIO || 'mix';
const DATA_DIR = (__ENV.DATA_DIR || '../data').replace(/\/$/, '');
const RACERS = Number(__ENV.RACERS || 60);
const SAMPLE = Number(__ENV.SAMPLE || 1500);
const JSON_HEADERS = { 'Content-Type': 'application/json' };

// Affected PNRs: every PNR with a flight in storm.json. Read once, shared by all virtual users.
const affected = new SharedArray('affected', function () {
  const storm = JSON.parse(open(DATA_DIR + '/storm.json'));
  const cancelled = {};
  storm.flight_ids.forEach((id) => { cancelled[id] = true; });
  const lines = open(DATA_DIR + '/bookings.csv').split('\n');
  const header = lines[0].split(',');
  const iPnr = header.indexOf('pnr');
  const iFlight = header.indexOf('flight_id');
  const seen = {};
  const out = [];
  for (let i = 1; i < lines.length; i++) {
    const cols = lines[i].split(',');
    if (cols.length < header.length) continue;
    if (cancelled[cols[iFlight]] && !seen[cols[iPnr]]) {
      seen[cols[iPnr]] = true;
      out.push(cols[iPnr]);
    }
  }
  return out;
});

const won = new Counter('race_changes_won');
const lost = new Counter('race_rejected_422');

const scenarios = {
  mix: { executor: 'constant-vus', vus: Number(__ENV.VUS || 50), duration: __ENV.DURATION || '2m', exec: 'mix' },
  race: { executor: 'per-vu-iterations', vus: RACERS, iterations: 1, maxDuration: '2m', exec: 'race' },
};
if (!scenarios[SCENARIO]) throw new Error('SCENARIO must be mix or race');

export const options = {
  scenarios: { [SCENARIO]: scenarios[SCENARIO] },
  setupTimeout: '10m',
  thresholds: SCENARIO === 'mix'
    ? {
        'http_req_duration{name:get_pnr}': ['p(95)<1000'],
        'http_req_duration{name:select}': ['p(95)<1000'],
        'http_req_failed{name:get_pnr}': ['rate<0.01'],
      }
    : { checks: ['rate==1.0'] },
};

function newKey() {
  return 'k6-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2) + '-' + __VU + '-' + __ITER;
}

function auth(token, extra) {
  return { headers: Object.assign({ Authorization: 'Bearer ' + token }, JSON_HEADERS, extra || {}) };
}

function signIn() {
  const res = http.post(BASE_URL + '/api/auth/staff',
    JSON.stringify({ username: __ENV.AGENT_USER, password: __ENV.AGENT_PASS }), { headers: JSON_HEADERS, tags: { name: 'sign_in' } });
  if (res.status !== 200) fail('Agent sign-in failed with HTTP ' + res.status + '. Set AGENT_USER and AGENT_PASS.');
  return res.json('token');
}

function inventory(token) {
  const res = http.get(BASE_URL + '/api/ops/flights', auth(token));
  if (res.status !== 200) fail('GET /api/ops/flights failed with HTTP ' + res.status);
  const free = {};
  const oversold = [];
  res.json('flights').forEach((f) => {
    ['ECONOMY', 'BUSINESS'].forEach((c) => {
      const cab = f.cabins[c];
      free[f.flight_id + '|' + c] = cab.capacity - cab.sold;
      if (cab.sold > cab.capacity) oversold.push(f.flight_id + ' ' + c + ' ' + cab.sold + '/' + cab.capacity);
    });
  });
  return { free: free, oversold: oversold };
}

function legsOf(journey) {
  return (journey && journey.legs) || [];
}

export function setup() {
  if (affected.length === 0) fail('No affected PNRs. Check DATA_DIR, data/storm.json and data/bookings.csv.');
  const token = signIn();
  if (SCENARIO !== 'race') return { token: token };

  // Read a sample of affected PNRs and collect who wants which flight in option 2 or 3.
  const step = Math.max(1, Math.floor(affected.length / SAMPLE));
  const pnrs = [];
  for (let i = 0; i < affected.length && pnrs.length < SAMPLE; i += step) pnrs.push(affected[i]);
  const demand = {};
  const held = {};
  for (let i = 0; i < pnrs.length; i += 50) {
    const reqs = pnrs.slice(i, i + 50).map((p) => ['GET', BASE_URL + '/api/ops/pnr/' + p, null, auth(token)]);
    http.batch(reqs).forEach((res, k) => {
      if (res.status !== 200) return;
      const b = res.json();
      if (b.status !== 'REBOOKED') return;
      const mine = {};
      legsOf(b.current_journey).forEach((l) => { mine[l.flight_id] = true; });
      held[b.pnr] = JSON.stringify(b.current_journey);
      (b.options || []).filter((o) => o.option > 1).forEach((o) => {
        legsOf(o.journey).forEach((l) => {
          if (mine[l.flight_id] || l.kept || !l.economy || l.business) return;
          (demand[l.flight_id] = demand[l.flight_id] || []).push({ pnr: b.pnr, option: o.option, size: l.economy });
        });
      });
    });
  }
  // Choose the flight with the fewest free Economy seats that more travellers want than it can take.
  const inv = inventory(token);
  let target = null;
  Object.keys(demand).forEach((fid) => {
    const free = inv.free[fid + '|ECONOMY'];
    const want = demand[fid].reduce((s, d) => s + d.size, 0);
    if (free >= 1 && want >= free + 3 && demand[fid].length >= 5) {
      if (!target || free < target.free || (free === target.free && want > target.want)) {
        target = { flight_id: fid, free: free, freeBus: inv.free[fid + '|BUSINESS'], want: want };
      }
    }
  });
  if (!target) fail('No flight has more demand than seats. Reset, send the storm, and run the race on fresh data.');
  const racers = demand[target.flight_id].slice(0, RACERS);
  console.log('Race target ' + target.flight_id + ': ' + target.free + ' free Economy seats, ' + racers.length + ' agents, ' + target.want + ' travellers want it');
  return { token: token, target: target, racers: racers, held: held };
}

let myToken = null;

export function mix(data) {
  if (!myToken) myToken = data.token;
  const pnr = affected[Math.floor(Math.random() * affected.length)];
  const res = http.get(BASE_URL + '/api/ops/pnr/' + pnr, Object.assign(auth(myToken), { tags: { name: 'get_pnr' } }));
  check(res, { 'GET PNR is 200': (r) => r.status === 200 });
  if (res.status === 200 && res.json('status') === 'REBOOKED' && Math.random() < 0.10) {
    const sel = http.post(BASE_URL + '/api/ops/pnr/' + pnr + '/select', JSON.stringify({ option: 1 }),
      Object.assign(auth(myToken, { 'Idempotency-Key': newKey() }), { tags: { name: 'select' } }));
    check(sel, { 'select is 200 or 422': (r) => r.status === 200 || r.status === 422 });
  }
  sleep(0.5);
}

export function race(data) {
  const i = exec.vu.idInTest - 1;
  if (!data.racers || i >= data.racers.length) return;
  const r = data.racers[i];
  const res = http.post(BASE_URL + '/api/ops/pnr/' + r.pnr + '/select', JSON.stringify({ option: r.option }),
    Object.assign(auth(data.token, { 'Idempotency-Key': newKey() }), { tags: { name: 'select' } }));
  if (res.status === 200) won.add(1);
  else if (res.status === 422) lost.add(1);
  check(res, { 'select returns 200 or 422': (x) => x.status === 200 || x.status === 422 });
}

export function teardown(data) {
  if (SCENARIO !== 'race' || !data.racers) return;
  const inv = inventory(data.token);
  check(inv.oversold, { 'no cabin is oversold': (o) => o.length === 0 });
  if (inv.oversold.length) console.error('Oversold: ' + inv.oversold.join(', '));
  let movedEco = 0;
  let movedBus = 0;
  let losersKeep = true;
  data.racers.forEach((r) => {
    const res = http.get(BASE_URL + '/api/ops/pnr/' + r.pnr, auth(data.token));
    if (res.status !== 200) return;
    const b = res.json();
    const leg = legsOf(b.current_journey).filter((l) => l.flight_id === data.target.flight_id)[0];
    if (b.status === 'CHANGED' && leg) {
      movedEco += leg.economy;
      movedBus += leg.business;
    } else if (b.status !== 'REBOOKED' || JSON.stringify(b.current_journey) !== data.held[r.pnr]) {
      losersKeep = false;
    }
  });
  check(movedEco, { 'travellers moved into Economy are not more than its free seats': (m) => m <= data.target.free });
  check(movedBus, { 'upgrades into Business are not more than its free seats': (m) => m <= data.target.freeBus });
  check(losersKeep, { 'rejected agents keep the held seats (R8)': (k) => k === true });
  console.log('Race result: ' + movedEco + ' Economy and ' + movedBus + ' Business travellers moved into ' + data.target.flight_id);
}
