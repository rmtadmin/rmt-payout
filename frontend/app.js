// RMT Payout — Mini App Frontend

const tg = window.Telegram.WebApp;
tg.ready();
tg.expand();

const API_BASE = '';  // same origin
const headers = {
    'Content-Type': 'application/json',
    'X-Init-Data': tg.initData,
};

// --- API helpers ---

async function api(path, options = {}) {
    const res = await fetch(`${API_BASE}/api${path}`, {
        headers,
        ...options,
    });
    if (!res.ok) {
        console.error(`API error: ${res.status} ${path}`);
        return null;
    }
    return res.json();
}

// --- Load profile ---

async function loadProfile() {
    const data = await api('/me');
    if (!data) return;

    const nameEl = document.getElementById('name');
    const avatarEl = document.getElementById('avatar');
    const joinedEl = document.getElementById('joined');

    nameEl.textContent = data.first_name || data.username || 'Worker';
    avatarEl.textContent = (data.first_name || '?')[0].toUpperCase();

    if (data.joined_at) {
        const date = new Date(data.joined_at);
        joinedEl.textContent = `Since ${date.toLocaleDateString('en', { month: 'short', year: 'numeric' })}`;
    }
}

// --- Load stats ---

async function loadStats() {
    const data = await api('/stats');
    if (!data) return;

    document.getElementById('stat-earned').textContent = `$${data.total_earned_usd}`;
    document.getElementById('stat-pending').textContent = `$${data.pending_usd}`;
    document.getElementById('stat-tasks').textContent = data.total_tasks;
}

// --- Load wallet ---

async function loadWallet() {
    const data = await api('/wallet');
    if (!data) return;

    const notConnected = document.getElementById('wallet-status');
    const connected = document.getElementById('wallet-connected');
    const addressEl = document.getElementById('wallet-address');

    if (data.connected) {
        notConnected.style.display = 'none';
        connected.style.display = 'block';
        // Shorten address: UQ...abc...xyz
        const addr = data.wallet_address;
        addressEl.textContent = addr.length > 20
            ? `${addr.slice(0, 8)}...${addr.slice(-8)}`
            : addr;
    } else {
        notConnected.style.display = 'block';
        connected.style.display = 'none';
    }
}

// --- Load payouts ---

async function loadPayouts() {
    const data = await api('/payouts');
    if (!data) return;

    const list = document.getElementById('payouts-list');

    if (data.length === 0) {
        list.innerHTML = '<div class="empty-state">No payouts yet</div>';
        return;
    }

    list.innerHTML = data.map(p => {
        const date = p.created_at
            ? new Date(p.created_at).toLocaleDateString('en', { day: '2-digit', month: '2-digit' })
            : '';
        const statusClass = p.status;
        const statusIcon = p.status === 'completed' ? '&#10003;' : p.status === 'pending' ? '&#9679;' : '&#10007;';

        return `
            <div class="payout-item">
                <div>
                    <div class="payout-date">${date}</div>
                    ${p.tonviewer_url
                        ? `<a class="payout-tx" href="${p.tonviewer_url}" target="_blank">tx:${(p.tx_hash || '').slice(0, 8)}...</a>`
                        : ''
                    }
                </div>
                <div style="text-align:right">
                    <div class="payout-amount">$${p.amount_usd.toFixed(2)}</div>
                    <div class="payout-status ${statusClass}">${statusIcon} ${p.status}</div>
                </div>
            </div>
        `;
    }).join('');
}

// --- Wallet connect (simplified — saves address from prompt) ---
// TODO: Replace with TON Connect SDK for production

document.getElementById('btn-connect')?.addEventListener('click', async () => {
    // In production, use TON Connect here
    // For MVP, prompt for address
    const address = prompt('Enter your TON wallet address (UQ... or EQ...):');
    if (!address) return;

    const result = await api('/wallet/connect', {
        method: 'POST',
        body: JSON.stringify({ address }),
    });

    if (result?.ok) {
        tg.showAlert('Wallet connected!');
        loadWallet();
    } else {
        tg.showAlert('Invalid address. Use UQ... or EQ... format.');
    }
});

document.getElementById('btn-change')?.addEventListener('click', async () => {
    const address = prompt('Enter new TON wallet address:');
    if (!address) return;

    const result = await api('/wallet/connect', {
        method: 'POST',
        body: JSON.stringify({ address }),
    });

    if (result?.ok) {
        tg.showAlert('Wallet updated!');
        loadWallet();
    }
});

// --- Init ---

(async () => {
    await Promise.all([loadProfile(), loadStats(), loadWallet(), loadPayouts()]);
})();
