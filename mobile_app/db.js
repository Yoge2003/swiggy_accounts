const DB_NAME = 'SwiggyFinanceDB';
const DB_VERSION = 1;
const STORE_NAME = 'transactions';

class FinanceDB {
    constructor() {
        this.db = null;
    }

    async init() {
        return new Promise((resolve, reject) => {
            const request = indexedDB.open(DB_NAME, DB_VERSION);

            request.onerror = (event) => reject('Database error: ' + event.target.errorCode);

            request.onupgradeneeded = (event) => {
                const db = event.target.result;
                if (!db.objectStoreNames.contains(STORE_NAME)) {
                    const store = db.createObjectStore(STORE_NAME, { keyPath: 'id', autoIncrement: true });
                    store.createIndex('date', 'date', { unique: false });
                    store.createIndex('type', 'type', { unique: false });
                    store.createIndex('category', 'category', { unique: false });
                }
            };

            request.onsuccess = (event) => {
                this.db = event.target.result;
                resolve(this.db);
            };
        });
    }

    async addTransaction(transaction) {
        return new Promise((resolve, reject) => {
            const tx = this.db.transaction(STORE_NAME, 'readwrite');
            const store = tx.objectStore(STORE_NAME);
            const request = store.add({
                ...transaction,
                amount: parseFloat(transaction.amount),
                createdAt: new Date().toISOString()
            });

            request.onsuccess = () => resolve(request.result);
            request.onerror = () => reject(request.error);
        });
    }

    async getAllTransactions() {
        return new Promise((resolve, reject) => {
            const tx = this.db.transaction(STORE_NAME, 'readonly');
            const store = tx.objectStore(STORE_NAME);
            const request = store.getAll();

            request.onsuccess = () => {
                // Sort by date descending
                const sorted = request.result.sort((a, b) => new Date(b.date) - new Date(a.date));
                resolve(sorted);
            };
            request.onerror = () => reject(request.error);
        });
    }

    async deleteTransaction(id) {
        return new Promise((resolve, reject) => {
            const tx = this.db.transaction(STORE_NAME, 'readwrite');
            const store = tx.objectStore(STORE_NAME);
            const request = store.delete(id);

            request.onsuccess = () => resolve();
            request.onerror = () => reject(request.error);
        });
    }

    async getSummary() {
        const transactions = await this.getAllTransactions();
        const summary = {
            netProfit: 0,
            income: 0,
            expense: 0,
            codInHand: 0,
            bankBalance: 0 // Simplified for now
        };

        transactions.forEach(t => {
            if (t.type === 'income') {
                summary.income += t.amount;
                summary.netProfit += t.amount;
            } else if (t.type === 'expense') {
                summary.expense += t.amount;
                summary.netProfit -= t.amount;
            } else if (t.type === 'transfer') {
                if (t.category === 'cod_collected') {
                    summary.codInHand += t.amount;
                } else if (t.category === 'upi_to_swiggy') {
                    summary.codInHand -= t.amount;
                }
            }
        });

        return summary;
    }

    async clearAll() {
        return new Promise((resolve, reject) => {
            const tx = this.db.transaction(STORE_NAME, 'readwrite');
            const store = tx.objectStore(STORE_NAME);
            const request = store.clear();
            request.onsuccess = () => resolve();
            request.onerror = () => reject(request.error);
        });
    }

    async importData(data) {
        const tx = this.db.transaction(STORE_NAME, 'readwrite');
        const store = tx.objectStore(STORE_NAME);
        for (const item of data) {
            delete item.id; // Let auto-increment handle it
            store.add(item);
        }
        return new Promise((resolve) => {
            tx.oncomplete = () => resolve();
        });
    }
}

const db = new FinanceDB();
export default db;
