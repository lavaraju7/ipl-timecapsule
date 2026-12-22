// What the dataset doesn't hold about each franchise: colours, and which names are the same club.

const TEAMS = {
  csk: ['CSK', '#fccb06', '#14130a'], mi: ['MI', '#0a4da2', '#fff'], kkr: ['KKR', '#3b215d', '#fff'],
  rcb: ['RCB', '#c8102e', '#fff'], dc: ['DC', '#2561ae', '#fff'], dd: ['DD', '#1b3a78', '#fff'],
  pbks: ['PBKS', '#dd1f2d', '#fff'], kxip: ['KXIP', '#a7131f', '#fff'], rr: ['RR', '#e0218a', '#fff'],
  srh: ['SRH', '#f4691f', '#1a0d04'], dcg: ['DCG', '#5b7186', '#fff'], ktk: ['KTK', '#7a3b8f', '#fff'],
  pwi: ['PWI', '#2a9fd6', '#04141c'], rps: ['RPS', '#62328f', '#fff'], gl: ['GL', '#d9480f', '#fff'],
  lsg: ['LSG', '#0b7a99', '#fff'], gt: ['GT', '#1c2438', '#fff'],
};
const RENAMED_TO = { dd: 'dc', kxip: 'pbks' };

export const shortName = (id) => TEAMS[id]?.[0] ?? id.toUpperCase();
export const colours = (id) => {
  const [, ground, text] = TEAMS[id] ?? ['', '#444', '#fff'];
  return `--team:${ground};--on-team:${text}`;
};
export const currentId = (id) => RENAMED_TO[id] ?? id;
/** Every id a club has played under, oldest name first. */
export const clubIds = (id) => [...Object.keys(RENAMED_TO).filter((old) => RENAMED_TO[old] === currentId(id)), currentId(id)];
