import { vi } from 'vitest';

globalThis.IS_REACT_ACT_ENVIRONMENT = true;

// jsdom에는 없지만 react-archer가 쓴다.
globalThis.ResizeObserver = class {
  observe() {}
  unobserve() {}
  disconnect() {}
};

window.alert = vi.fn();

// App.js가 불러올 때 ReactModal이 #root를 찾는다.
document.body.innerHTML = '<div id="root"></div>';
