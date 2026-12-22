// Pure text helpers. No DOM and no data loading, so they can be tested with node.

const HTML_ESCAPES = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
export const esc = (text) => String(text ?? '').replace(/[&<>"']/g, (c) => HTML_ESCAPES[c]);

export const number = (value) => (value == null ? '–' : Number(value).toLocaleString('en-IN'));

/** Price in lakh rupees, or null when unpriced or paid in dollars (as in the first seasons). */
export function rupeesInLakh({ priceLabel, priceInLakh }) {
  return priceInLakh != null && /lakh|crore/i.test(priceLabel || '') ? priceInLakh : null;
}

/** One short price style for all the ways the sources write it. */
export function price(entry) {
  const lakh = rupeesInLakh(entry);
  if (lakh == null) return entry.priceLabel || '';
  return lakh >= 100 ? `₹${+(lakh / 100).toFixed(2)} crore` : `₹${+lakh.toFixed(1)} lakh`;
}

const MOVEMENTS = {
  auction: 'Auction', trade: 'Trade', retained: 'Retained', replacement: 'Replacement', 'right-to-match': 'Right to match',
};

/** How a player joined. Without a published source we only know they were new to the squad. */
export function movement(kind, source) {
  const isPublished = String(source || '').startsWith('http');
  if (!isPublished && kind !== 'retained') return 'New to squad';
  return MOVEMENTS[kind] || 'New to squad';
}

/** Wikimedia Commons page with a photo's author and licence, or '' if the address isn't a Commons one. */
export function photoCredit(imageUrl) {
  const { pathname } = new URL(imageUrl);
  const file = pathname.match(/\/commons\/thumb\/.\/..\/([^/]+)/)?.[1] ?? pathname.match(/\/commons\/.\/..\/([^/]+)$/)?.[1] ?? pathname.match(/Special:FilePath\/([^/]+)$/)?.[1];
  return file ? `https://commons.wikimedia.org/wiki/File:${file}` : '';
}

/** [2008, 2009, 2011] -> "2008–2009, 2011" */
export function yearRanges(years) {
  const runs = [];
  for (const year of [...new Set(years)].sort((a, b) => a - b)) {
    const last = runs.at(-1);
    if (last && year === last[1] + 1) last[1] = year;
    else runs.push([year, year]);
  }
  return runs.map(([from, to]) => (from === to ? `${from}` : `${from}–${to}`)).join(', ');
}
