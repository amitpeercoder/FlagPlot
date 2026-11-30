// The site's worker, unchanged, and one message more for the report of speed: `memory`, which
// gives the byte length of the module's linear memory and the worker's JS heap. A harness file;
// it is not in the build and not on the site that is published.
import './worker.js';
import init from './module/sim_web.js';

const door = self.onmessage;
self.onmessage = async (message) => {
  if (message.data.fn !== 'memory') return door(message);
  const wasm = await init();
  const heap = typeof performance !== 'undefined' && performance.memory ? performance.memory.usedJSHeapSize : null;
  self.postMessage({ id: message.data.id, ok: JSON.stringify({ wasm: wasm.memory.buffer.byteLength, heap }) });
};
