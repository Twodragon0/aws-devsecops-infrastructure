import React, { act } from 'react';
import { createRoot } from 'react-dom/client';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';
import App from './App';
import { bulkPrices as bulkPricesQuery } from './graphql/queries';

const graphql = vi.hoisted(() => vi.fn());
vi.mock('aws-amplify/api', () => ({ generateClient: () => ({ graphql }) }));

const FAILED = 'Price retrieval failed';
let root;

async function renderApp(bulkPrices, distinctPops = []) {
  graphql.mockImplementation(async ({ query }) => ({
    data: query === bulkPricesQuery ? { bulkPrices } : { distinctPops },
  }));
  return mountApp();
}

async function mountApp() {
  root = createRoot(document.getElementById('root'));
  await act(async () => root.render(<App />));
  return document.body.textContent;
}

beforeEach(() => {
  graphql.mockReset();
  window.alert.mockClear();
  vi.spyOn(console, 'log').mockImplementation(() => {});
});

afterEach(async () => {
  await act(async () => root.unmount());
  vi.restoreAllMocks();
});

async function chooseRegion(container, name) {
  await act(async () => container.querySelector('.rw-dropdown-list-value').click());
  const option = [...container.querySelectorAll('[role="option"]')].find((o) => o.textContent === name);
  await act(async () => option.click());
}

test('loads prices for the default region and shows the calculator', async () => {
  const text = await renderApp(Array.from({ length: 33 }, () => ({ pricePerUnit: 0.05 })));

  expect(text).toContain('AWS Networking Costs Calculator');
  expect(text).not.toContain(FAILED);
  expect(window.alert).not.toHaveBeenCalled();
  const priceCalls = graphql.mock.calls.filter(([{ query }]) => query === bulkPricesQuery);
  expect(priceCalls).toHaveLength(1);
  const { ids } = priceCalls[0][0].variables;
  expect(ids).toHaveLength(33);
  expect(ids).toContain('att_vpc--US East (N. Virginia)');
});

test('disables the calculator when the server returns no prices', async () => {
  const text = await renderApp([]);

  expect(text).toContain(FAILED);
  expect(window.alert).toHaveBeenCalledTimes(1);
});

test('reports an inter-region price failure and closes the dialog', async () => {
  await renderApp(Array.from({ length: 33 }, () => ({ pricePerUnit: 0.05 })));
  graphql.mockRejectedValue(new Error('network down'));

  const checkbox = [...document.querySelectorAll('label')]
    .find((label) => label.textContent.trim() === 'Inter Region')
    .querySelector('input');
  await act(async () => checkbox.click());
  const dialog = document.querySelector('.Modal');
  await chooseRegion(dialog, 'Ohio');

  expect(graphql.mock.lastCall[0].variables.ids[0]).toBe('DT_InterRegion--US East (N. Virginia)---US East (Ohio)');
  expect(window.alert).toHaveBeenCalledWith('Sorry, an error occurred');
  expect(document.querySelector('.Modal')).toBeNull();
  expect(checkbox.checked).toBe(false);
});

test('disables the calculator when the first price request fails', async () => {
  graphql.mockRejectedValue(new Error('network down'));
  const text = await mountApp();

  expect(text).toContain(FAILED);
  expect(window.alert).toHaveBeenCalledTimes(1);
});

test('disables the calculator when prices fail after a region change', async () => {
  await renderApp(Array.from({ length: 33 }, () => ({ pricePerUnit: 0.05 })));
  graphql.mockRejectedValue(new Error('network down'));
  await chooseRegion(document.getElementById('root'), 'Seoul');

  expect(graphql.mock.lastCall[0].variables.ids).toContain('att_vpc--Asia Pacific (Seoul)');
  expect(document.body.textContent).toContain(FAILED);
  expect(window.alert).toHaveBeenCalledTimes(1);

  mockRequests(() => false);
  await chooseRegion(document.getElementById('root'), 'Ohio');
  expect(document.body.textContent).not.toContain(FAILED);
});

const PRICES = Array.from({ length: 33 }, () => ({ pricePerUnit: 0.05 }));
const POPS = [
  { pop: 'Virginia PoP', region: 'US East (N. Virginia)' },
  { pop: 'Other PoP', region: 'US East (N. Virginia)' },
  { pop: 'Seoul PoP', region: 'Asia Pacific (Seoul)' },
];

// fails(ids) is called with the requested price IDs, or with 'pops' for the location list
function mockRequests(fails) {
  graphql.mockImplementation(async ({ query, variables }) => {
    const isPrices = query === bulkPricesQuery;
    if (fails(isPrices ? variables.ids : 'pops')) throw new Error('network down');
    return { data: isPrices ? { bulkPrices: PRICES } : { distinctPops: POPS } };
  });
}

function directConnect() {
  const label = [...document.querySelectorAll('label')].find((l) => l.textContent.includes('Direct Connect'));
  return { label, text: label.textContent.trim(), input: label.querySelector('input') };
}

test.each([
  ['locations', (ids) => ids === 'pops'],
  ['prices', (ids) => ids[0].startsWith('DX_DT_')],
])('keeps Direct Connect off while its %s cannot be loaded', async (_, fails) => {
  mockRequests(fails);
  const text = await mountApp();

  expect(text).not.toContain(FAILED);
  expect(directConnect().text).toBe('Direct Connect (prices unavailable)');
  expect(directConnect().input.disabled).toBe(true);

  mockRequests(() => false);
  await chooseRegion(document.getElementById('root'), 'Seoul');
  expect(directConnect().text).toBe('Direct Connect');
  expect(directConnect().input.disabled).toBe(false);
  expect(window.alert).not.toHaveBeenCalled();
});

test('turns Direct Connect off when prices for a new location fail', async () => {
  mockRequests(() => false);
  await mountApp();
  await act(async () => directConnect().label.click());
  expect(document.body.textContent).toContain('DX PoP:Virginia PoP');
  expect(document.body.textContent).not.toContain(FAILED);

  const pick = async (from, to) => {
    const picker = [...document.querySelectorAll('.rw-dropdown-list-value')].filter((v) => v.textContent === from).pop();
    await act(async () => picker.click());
    const option = [...document.querySelectorAll('[role="option"]')].find((o) => o.textContent === to);
    await act(async () => option.click());
  };
  await pick('', 'Direct Connect');
  await act(async () => [...document.querySelectorAll('button')].find((b) => b.textContent === 'Add').click());
  expect(document.body.textContent).toContain('Total transfer:');

  mockRequests((ids) => ids.includes('dx_d_1G--Other PoP'));
  await pick('Virginia PoP', 'Other PoP');

  expect(window.alert.mock.calls).toEqual([['Direct Connect prices could not be loaded. Direct Connect has been turned off.']]);
  expect(directConnect().input.checked).toBe(false);
  expect(directConnect().input.disabled).toBe(true);
  expect(document.body.textContent).not.toContain('DX PoP:');
  expect(document.body.textContent).not.toContain('Total transfer:');
});

test('keeps Direct Connect off when its regional price is missing', async () => {
  graphql.mockImplementation(async ({ query, variables }) => {
    if (query !== bulkPricesQuery) return { data: { distinctPops: POPS } };
    return { data: { bulkPrices: PRICES.map((price, i) => (variables.ids[i]?.startsWith('att_dx--') ? null : price)) } };
  });
  await mountApp();

  expect(directConnect().input.disabled).toBe(true);
});

test('ignores a late response for a region that is no longer selected', async () => {
  mockRequests(() => false);
  await mountApp();
  let rejectSeoul;
  graphql.mockImplementation(({ query, variables }) => {
    if (query !== bulkPricesQuery) return Promise.resolve({ data: { distinctPops: POPS } });
    if (variables.ids[0] === 'att_vpc--Asia Pacific (Seoul)') return new Promise((_, reject) => { rejectSeoul = reject; });
    return Promise.resolve({ data: { bulkPrices: PRICES } });
  });
  const container = document.getElementById('root');
  await chooseRegion(container, 'Seoul');
  await chooseRegion(container, 'Ohio');
  await act(async () => rejectSeoul(new Error('network down')));

  expect(document.body.textContent).not.toContain(FAILED);
  expect(window.alert).not.toHaveBeenCalled();
});
