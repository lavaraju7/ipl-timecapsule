import test from 'node:test';
import assert from 'node:assert/strict';
import { esc, movement, photoCredit, price, rupeesInLakh, yearRanges } from '../app/js/format.js';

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
test('photos link to their credit page', () => {
  const page = 'https://commons.wikimedia.org/wiki/File:A_b.jpg';
  assert.equal(photoCredit('https://thumb.wikimedia.org/wikipedia/commons/thumb/7/77/A_b.jpg/330px-A_b.jpg?utm_source=x'), page);
  assert.equal(photoCredit('https://upload.wikimedia.org/wikipedia/commons/7/77/A_b.jpg'), page);
  assert.equal(photoCredit('https://commons.wikimedia.org/wiki/Special:FilePath/A_b.jpg?width=330'), page);
  assert.equal(photoCredit('https://example.com/a.jpg'), '');
});
test('text is escaped', () => assert.equal(esc('<b>"x"'), '&lt;b&gt;&quot;x&quot;'));
