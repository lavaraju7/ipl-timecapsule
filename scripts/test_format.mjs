import test from 'node:test';
import assert from 'node:assert/strict';
import { esc, movement, price, rupeesInLakh, yearRanges } from '../app/js/format.js';

test('prices are written one way whatever the source used', () => {
  assert.equal(price({ priceLabel: '₹ 3.4 crore (US$360,000)', priceInLakh: 340 }), '₹3.4 crore');
  assert.equal(price({ priceLabel: '150 lakh', priceInLakh: 150 }), '₹1.5 crore');
  assert.equal(price({ priceLabel: '30 lakh', priceInLakh: 30 }), '₹30 lakh');
  assert.equal(price({ priceLabel: '$1,800,000', priceInLakh: 18 }), '$1,800,000');
  assert.equal(price({ priceLabel: null, priceInLakh: null }), '');
});
test('dollar prices are never ranked as rupees', () => {
  assert.equal(rupeesInLakh({ priceLabel: '$1,800,000', priceInLakh: 18 }), null);
});
test('a signing without a published source is not called an auction buy', () => {
  assert.equal(movement('auction', 'inferred-from-rosters'), 'New to squad');
  assert.equal(movement('auction', 'https://en.wikipedia.org/'), 'Auction');
  assert.equal(movement('retained', 'inferred-from-rosters'), 'Retained');
});
test('years collapse into ranges', () => assert.equal(yearRanges([2011, 2008, 2009, 2009]), '2008–2009, 2011'));
test('text is escaped', () => assert.equal(esc('<b>"x"'), '&lt;b&gt;&quot;x&quot;'));
