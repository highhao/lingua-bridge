import test from 'node:test';
import assert from 'node:assert/strict';
import { createListening } from '../src/domain/listening.js';

function route(isolated = true) {
  const output = new Set();
  const destination = {};
  const source = {
    connect(to) {
      assert.equal(to, destination);
      assert.equal(output.size, 0);
      output.add('original');
    },
    disconnect(to) {
      assert.equal(to, destination);
      output.delete('original');
    }
  };
  const gate = createListening({
    play: () => output.add('translated'),
    clear: () => output.delete('translated')
  });
  gate.attach(source, { destination }, isolated);
  return { gate, output };
}

test('four independent combinations, including switching during playback', () => {
  const send = route();
  const receive = route();
  function check(a, b) {
    send.gate.play(1);
    receive.gate.play(1);
    assert.deepEqual([...send.output], [a]);
    assert.deepEqual([...receive.output], [b]);
  }
  check('translated', 'translated');
  send.gate.toggle();
  check('original', 'translated');
  receive.gate.toggle();
  check('original', 'original');
  send.gate.toggle();
  check('translated', 'original');
  for (const { gate, output } of [send, receive]) {
    gate.clear();
    gate.play(2);
    assert.equal(output.size, 0);
  }
});

test('unconfirmed suppression leaves only browser audio', () => {
  const { gate, output } = route(false);
  gate.toggle();
  gate.play(1);
  assert.equal(gate.original.value, true);
  assert.equal(output.size, 0);
});
