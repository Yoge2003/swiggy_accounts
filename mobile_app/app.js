import db from './db.js';

// --- CONFIG & STATE ---
let currentView = 'dashboard';
let addFormType = 'income';
let charts = {};

const categories = {
    income: [
        { id: 'swiggy_earnings', label: 'Swiggy Earnings', icon: '💰' }
    ],
    expense: [
        { id: 'petrol', label: 'Petrol', icon: '⛽' },
        { id: 'home_cash', label: 'Home Cash', icon: '🏠' },
        { id: 'home_upi', label: 'Home UPI', icon: '📲' },
        { id: 'food', label: 'Food', icon: '🍔' },
        { id: 'bike_service', label: 'Bike Service', icon: '🔧' },
        { id: 'other', label: 'Other', icon: '🧾' }
    ],
    transfer: [
        { id: 'cod_collected', label: 'COD Collected (In Hand)', icon: '💵' },
        { id: 'upi_to_swiggy', label: 'Settled to Swiggy (UPI)', icon: '🔄' }
    ]
};

// --- INITIALIZATION ---
window.addEventListener('DOMContentLoaded', async () => {
    try {
        await db.init();
        initApp();
    } catch (e) {
        alert("Database error: " + e);
    }
});

function initApp() {
    // Set default date to today
    document.getElementById('in-date').valueAsDate = new Date();
    
    // Initial category load
    updateCategoryOptions();

    // Attach switchers to window for global access
    window.switchView = switchView;
    window.switchAddTab = switchAddTab;
    window.exportData = exportData;
    window.clearData = clearData;
    window.deleteTransaction = deleteTransaction;

    // Form submission
    document.getElementById('add-form').addEventListener('submit', handleAddTransaction);

    // Import listener
    document.getElementById('import-file').addEventListener('change', handleImport);

    // Initial render
    renderDashboard();
}

// --- VIEW NAVIGATION ---
function switchView(viewId, el) {
    // Hide all views
    document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
    // Show target view
    document.getElementById(`view-${viewId}`).classList.add('active');
    
    // Update nav active state
    if (el) {
        document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
        el.classList.add('active');
    }

    currentView = viewId;

    // Refresh view data
    if (viewId === 'dashboard') renderDashboard();
    if (viewId === 'history') renderHistory();
    if (viewId === 'analytics') renderAnalytics();
}

function switchAddTab(type, el) {
    addFormType = type;
    document.getElementById('in-type').value = type;
    
    // Update tabs
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    el.classList.add('active');
    
    updateCategoryOptions();
}

function updateCategoryOptions() {
    const select = document.getElementById('in-category');
    select.innerHTML = '';
    categories[addFormType].forEach(cat => {
        const opt = document.createElement('option');
        opt.value = cat.id;
        opt.textContent = `${cat.icon} ${cat.label}`;
        select.appendChild(opt);
    });
}

// --- DATA RENDERING ---
async function renderDashboard() {
    const summary = await db.getSummary();
    const transactions = await db.getAllTransactions();

    document.getElementById('dash-net-profit').textContent = `₹${summary.netProfit.toLocaleString('en-IN', { minimumFractionDigits: 2 })}`;
    document.getElementById('dash-cod-hand').textContent = `₹${summary.codInHand.toLocaleString('en-IN', { minimumFractionDigits: 2 })}`;
    document.getElementById('dash-total-expense').textContent = `₹${summary.expense.toLocaleString('en-IN', { minimumFractionDigits: 2 })}`;

    const recentList = document.getElementById('recent-list');
    recentList.innerHTML = '';
    
    const recent = transactions.slice(0, 5);
    if (recent.length === 0) {
        recentList.innerHTML = '<p style="text-align:center; padding:20px; color:var(--text-muted);">No records yet.</p>';
    } else {
        recent.forEach(t => {
            recentList.appendChild(createTxnElement(t));
        });
    }
}

async function renderHistory() {
    const transactions = await db.getAllTransactions();
    const list = document.getElementById('full-list');
    list.innerHTML = '';
    
    if (transactions.length === 0) {
        list.innerHTML = '<p style="text-align:center; padding:20px; color:var(--text-muted);">No records yet.</p>';
    } else {
        transactions.forEach(t => {
            list.appendChild(createTxnElement(t, true));
        });
    }
}

function createTxnElement(t, showDelete = false) {
    const div = document.createElement('div');
    div.className = 'txn-item';
    
    // Find category icon
    let catObj = null;
    for (let type in categories) {
        catObj = categories[type].find(c => c.id === t.category);
        if (catObj) break;
    }
    const icon = catObj ? catObj.icon : '📝';
    const label = catObj ? catObj.label : t.category;

    let amountClass = 'amount-neutral';
    let prefix = '';
    if (t.type === 'income') { amountClass = 'amount-plus'; prefix = '+'; }
    else if (t.type === 'expense') { amountClass = 'amount-minus'; prefix = '-'; }

    div.innerHTML = `
        <div class="txn-icon" style="background: ${t.type === 'income' ? 'rgba(34,197,94,0.1)' : t.type === 'expense' ? 'rgba(239,68,68,0.1)' : 'rgba(15,23,42,0.05)'}">
            ${icon}
        </div>
        <div class="txn-info">
            <div class="txn-title">${label}</div>
            <div class="txn-meta">${new Date(t.date).toLocaleDateString('en-GB')} ${t.description ? '• ' + t.description : ''}</div>
        </div>
        <div class="txn-amount ${amountClass}">
            ${prefix}₹${t.amount.toFixed(0)}
            ${showDelete ? `<i class="fa-solid fa-trash" style="margin-left: 10px; color: #ccc; cursor: pointer; font-size: 14px;" onclick="deleteTransaction(${t.id})"></i>` : ''}
        </div>
    `;
    return div;
}

// --- FORM HANDLING ---
async function handleAddTransaction(e) {
    e.preventDefault();
    
    const data = {
        date: document.getElementById('in-date').value,
        amount: document.getElementById('in-amount').value,
        type: document.getElementById('in-type').value,
        category: document.getElementById('in-category').value,
        description: document.getElementById('in-desc').value
    };

    if (data.amount <= 0) return alert("Enter valid amount");

    await db.addTransaction(data);
    
    // Reset form
    document.getElementById('in-amount').value = '';
    document.getElementById('in-desc').value = '';
    
    // Switch to dashboard
    switchView('dashboard', document.querySelector('.nav-item'));
}

async function deleteTransaction(id) {
    if (confirm("Delete this record?")) {
        await db.deleteTransaction(id);
        renderHistory();
        renderDashboard();
    }
}

// --- ANALYTICS ---
async function renderAnalytics() {
    const transactions = await db.getAllTransactions();
    
    // Data processing
    const summary = { income: 0, expense: 0 };
    const catData = {};
    
    transactions.forEach(t => {
        if (t.type === 'income') summary.income += t.amount;
        if (t.type === 'expense') {
            summary.expense += t.amount;
            catData[t.category] = (catData[t.category] || 0) + t.amount;
        }
    });

    // Income vs Expense Chart
    const ctxIE = document.getElementById('incomeExpenseChart').getContext('2d');
    if (charts.ie) charts.ie.destroy();
    charts.ie = new Chart(ctxIE, {
        type: 'doughnut',
        data: {
            labels: ['Earnings', 'Loss'],
            datasets: [{
                data: [summary.income, summary.expense],
                backgroundColor: ['#22c55e', '#ef4444'],
                borderWidth: 0
            }]
        },
        options: {
            plugins: { title: { display: true, text: 'Income vs Loss' } }
        }
    });

    // Category Breakdown Chart
    const ctxCat = document.getElementById('categoryChart').getContext('2d');
    if (charts.cat) charts.cat.destroy();
    
    const catLabels = Object.keys(catData).map(id => {
        const cat = categories.expense.find(c => c.id === id);
        return cat ? cat.label : id;
    });
    
    charts.cat = new Chart(ctxCat, {
        type: 'bar',
        data: {
            labels: catLabels,
            datasets: [{
                label: 'Expense by Category',
                data: Object.values(catData),
                backgroundColor: '#f97316',
                borderRadius: 8
            }]
        }
    });
}

// --- EXPORT / IMPORT ---
async function exportData() {
    const transactions = await db.getAllTransactions();
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(transactions));
    const downloadAnchorNode = document.createElement('a');
    downloadAnchorNode.setAttribute("href", dataStr);
    downloadAnchorNode.setAttribute("download", `swiggy_finance_backup_${new Date().toISOString().slice(0,10)}.json`);
    document.body.appendChild(downloadAnchorNode);
    downloadAnchorNode.click();
    downloadAnchorNode.remove();
}

async function handleImport(e) {
    const file = e.target.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = async (event) => {
        try {
            const data = JSON.parse(event.target.result);
            if (confirm(`Import ${data.length} records? This will add to existing data.`)) {
                await db.importData(data);
                alert("Import successful!");
                location.reload();
            }
        } catch (err) {
            alert("Invalid file format");
        }
    };
    reader.readAsText(file);
}

async function clearData() {
    if (confirm("⚠️ CAUTION: This will delete ALL your data forever. Are you sure?")) {
        await db.clearAll();
        location.reload();
    }
}
