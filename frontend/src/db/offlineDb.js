/**
 * IndexedDB offline storage using the `idb` library.
 * Caches prediction zones and queues catch logs for offline-first operation.
 */
import { openDB } from 'idb';

const DB_NAME = 'samudravanni-offline';
const DB_VERSION = 1;

let dbPromise;

function getDb() {
  if (!dbPromise) {
    dbPromise = openDB(DB_NAME, DB_VERSION, {
      upgrade(db) {
        // Cached prediction zones
        if (!db.objectStoreNames.contains('zones')) {
          db.createObjectStore('zones', { keyPath: 'zone_id' });
        }
        // Offline catch log queue
        if (!db.objectStoreNames.contains('catchQueue')) {
          db.createObjectStore('catchQueue', { keyPath: 'client_id' });
        }
        // General key-value store
        if (!db.objectStoreNames.contains('kv')) {
          db.createObjectStore('kv');
        }
      },
    });
  }
  return dbPromise;
}

// ── Zones Cache ──────────────────────────────────────────────────────────────

export async function cacheZones(zones) {
  const db = await getDb();
  const tx = db.transaction('zones', 'readwrite');
  await tx.store.clear();
  for (const zone of zones) {
    await tx.store.put(zone);
  }
  await tx.done;
}

export async function getCachedZones() {
  const db = await getDb();
  return db.getAll('zones');
}

// ── Catch Queue (offline-first) ──────────────────────────────────────────────

export async function queueCatch(catchData) {
  const db = await getDb();
  const clientId = `catch-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
  await db.put('catchQueue', { ...catchData, client_id: clientId });
  return clientId;
}

export async function getQueuedCatches() {
  const db = await getDb();
  return db.getAll('catchQueue');
}

export async function clearQueuedCatch(clientId) {
  const db = await getDb();
  await db.delete('catchQueue', clientId);
}

export async function clearAllQueuedCatches() {
  const db = await getDb();
  const tx = db.transaction('catchQueue', 'readwrite');
  await tx.store.clear();
  await tx.done;
}

// ── Key-Value Store ──────────────────────────────────────────────────────────

export async function kvSet(key, value) {
  const db = await getDb();
  await db.put('kv', value, key);
}

export async function kvGet(key) {
  const db = await getDb();
  return db.get('kv', key);
}
