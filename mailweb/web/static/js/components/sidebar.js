import { h, render } from '../util/dom.js';
import { buildHash } from '../router.js';
import { errorState } from './errorState.js';
import { folderCounts } from '../util/format.js';
import { icon } from '../util/icons.js';
import { spinner } from '../util/spinner.js';

// "12 (340)": unread count, then the total in brackets. With nothing unread only "(340)" is shown.
function countLabel(folder) {
  const counts = folderCounts(folder.unseen, folder.messages);
  return counts && h('span', { class: `count${folder.unseen > 0 ? ' has-unread' : ''}`, title: counts.label },
    counts.unread && h('span', { class: 'unread' }, counts.unread), counts.unread && ' ', h('span', { class: 'total' }, counts.total));
}

export function mountSidebar(root, store, actions, { onEditAccount }) {
  store.select((s) => [s.folders, s.route.account, s.route.folder, s.foldersError, s.accounts, s.foldersLoading],
    ([folders, accountId, current, error, accounts, loading]) => {
      const account = accounts.find((a) => a.id === accountId);
      render(root,
        account && h('div', { class: 'account-bar' },
          account.tls && h('span', { class: 'account-lock', title: 'Connection to the mail server is encrypted (TLS)', role: 'img', 'aria-label': 'Encrypted connection (TLS)' }, icon('lock', 16)),
          h('span', { class: 'account-name', title: `${account.user}@${account.host}` }, account.name),
          // The icons float over the right end of the row (out of the layout), so the name can use the whole width.
          h('div', { class: 'account-actions' },
            h('button', {
              class: 'icon-btn edit-account',
              title: 'Edit name and connection settings',
              'aria-label': `Edit account ${account.name}`,
              onClick: () => onEditAccount(account),
            }, icon('edit', 18)),
            h('button', {
              class: 'icon-btn remove-account',
              title: 'Remove this account from the client (mail on the server is untouched)',
              'aria-label': `Remove account ${account.name}`,
              onClick: () => confirm(`Remove “${account.name}” from this client?\n\nIts saved login and everything cached for it will be erased. Mail on the server is not touched.`) && actions.removeAccount(account.id),
            }, icon('trash', 18)))),
        loading && folders.length === 0 && spinner('Loading folders…', { small: true }),
        error && errorState(error, { compact: true }),
        h('nav', {}, folders.map((folder) => {
          const parts = folder.name.split('/');
          return h('a', {
            class: `folder${folder.name === current ? ' active' : ''}`,
            href: buildHash({ account: accountId, folder: folder.name }),
            style: `padding-left:${12 + (parts.length - 1) * 14}px`,
            onClick: () => document.body.classList.remove('sidebar-open'),
          }, h('span', { class: 'folder-name' }, parts[parts.length - 1]),
          countLabel(folder));
        })));
    });
}
