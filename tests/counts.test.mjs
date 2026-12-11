import test from 'node:test';
import assert from 'node:assert/strict';

const { folderCounts } = await import('../mailweb/web/static/js/util/format.js');

test('folder counts read "unread (total)"', () => {
  assert.deepEqual(folderCounts(12, 340, 'en-US'), { unread: '12', total: '(340)', label: '12 unread of 340 messages' });
  assert.equal(folderCounts(1, 1, 'en-US').unread, '1');
});

test('with nothing unread the zero is not shown, only the total in brackets', () => {
  assert.deepEqual(folderCounts(0, 340, 'en-US'), { unread: '', total: '(340)', label: '0 unread of 340 messages' });
  assert.equal(folderCounts(undefined, 5, 'en-US').unread, '');
});

test('big numbers get thousands separators, empty folders show nothing', () => {
  assert.equal(folderCounts(1204, 98765, 'en-US').total, '(98,765)');
  assert.equal(folderCounts(0, 0, 'en-US'), null);
  assert.equal(folderCounts(undefined, undefined, 'en-US'), null);
});
