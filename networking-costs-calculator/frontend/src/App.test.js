import React, { act } from 'react';
import { createRoot } from 'react-dom/client';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';
import App from './App';
import { bulkPrices as bulkPricesQuery } from './graphql/queries';

const graphql = vi.hoisted(() => vi.fn());
vi.mock('aws-amplify/api', () => ({ generateClient: () => ({ graphql }) }));

const FAILED = 'Price retrieval failed';
let root;

async function renderApp(bulkPrices) {
  graphql.mockImplementation(async ({ query }) => ({
    data: query === bulkPricesQuery ? { bulkPrices } : { distinctPops: [] },
  }));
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
  await act(async () => dialog.querySelector('.rw-dropdown-list-value').click());
  const option = [...dialog.querySelectorAll('[role="option"]')].find((o) => o.textContent === 'Ohio');
  await act(async () => option.click());

  expect(graphql.mock.lastCall[0].variables.ids[0]).toBe('DT_InterRegion--US East (N. Virginia)---US East (Ohio)');
  expect(window.alert).toHaveBeenCalledWith('Sorry, an error occurred');
  expect(document.querySelector('.Modal')).toBeNull();
  expect(checkbox.checked).toBe(false);
});
