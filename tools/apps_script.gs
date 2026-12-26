/**
 * Becher-Zug — Google Apps Script Sync Backend
 *
 * Setup (2 Minuten):
 * 1. Neues Google Sheet erstellen (https://sheets.new), z. B. "Becher-Zug".
 * 2. Menü: Erweiterungen -> Apps Script.
 * 3. Diesen gesamten Code einfügen und speichern.
 * 4. Oben rechts: Bereitstellen -> Neue Bereitstellung -> Typ: Web-App
 *    - Ausführen als: Ich
 *    - Zugriff: Jeder (Anyone)
 *    - Bereitstellen -> Berechtigungen erteilen -> Web-App-URL (.../exec) kopieren.
 * 5. URL entweder in index.html bei DEFAULT_SYNC_URL eintragen (dann funktioniert es
 *    sofort auf allen Geräten) ODER in der App unter Einstellungen -> Sync einfügen.
 */

const EVENTS_SHEET = 'Events';
const DAILY_SHEET = 'Tagesstatistik';

function getOrCreateSheets() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let ev = ss.getSheetByName(EVENTS_SHEET);
  if (!ev) {
    ev = ss.insertSheet(EVENTS_SHEET);
    ev.appendRow(['timestamp', 'id', 'action', 'day', 'value']);
    ev.setFrozenRows(1);
  }
  let daily = ss.getSheetByName(DAILY_SHEET);
  if (!daily) {
    daily = ss.insertSheet(DAILY_SHEET);
    daily.appendRow(['Datum', 'Becher', 'Ziel erreicht']);
    daily.setFrozenRows(1);
  }
  return { ev, daily };
}

function computeState(evSheet) {
  const lastRow = evSheet.getLastRow();
  let goal = 7;
  const history = {};
  const seenIds = {};

  if (lastRow >= 2) {
    const rows = evSheet.getRange(2, 1, lastRow - 1, 5).getValues();
    let startIdx = 0;
    for (let i = 0; i < rows.length; i++) {
      const id = String(rows[i][1] || '');
      if (id) seenIds[id] = true;
      if (String(rows[i][2]) === 'reset') startIdx = i + 1;
    }
    for (let i = startIdx; i < rows.length; i++) {
      const action = String(rows[i][2] || '');
      const rawDay = rows[i][3];
      const day = rawDay instanceof Date
        ? Utilities.formatDate(rawDay, Session.getScriptTimeZone(), 'yyyy-MM-dd')
        : String(rawDay || '').slice(0, 10);
      const val = Number(rows[i][4] || 0);
      if (action === 'add' && day) {
        history[day] = (history[day] || 0) + (val || 1);
      } else if (action === 'undo' && day) {
        const next = Math.max(0, (history[day] || 0) - 1);
        if (next > 0) history[day] = next;
        else delete history[day];
      } else if (action === 'goal' && val >= 1 && val <= 15) {
        goal = Math.round(val);
      }
    }
  }

  let total = 0;
  Object.keys(history).forEach(d => { total += history[d]; });
  return { total, history, goal, seenIds };
}

function updateDailySheet(dailySheet, history, goal) {
  const days = Object.keys(history).sort().reverse(); // newest first
  const rows = days.map(d => [d, history[d], history[d] >= goal ? 'Ja ⭐' : '']);
  const lastRow = dailySheet.getLastRow();
  if (lastRow >= 2) dailySheet.getRange(2, 1, lastRow - 1, 3).clearContent();
  if (rows.length) dailySheet.getRange(2, 1, rows.length, 3).setValues(rows);
}

function jsonOut(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

function doGet() {
  const { ev } = getOrCreateSheets();
  const st = computeState(ev);
  return jsonOut({
    ok: true,
    total: st.total,
    history: st.history,
    goal: st.goal,
    updatedAt: new Date().toISOString()
  });
}

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(15000);
  try {
    const { ev, daily } = getOrCreateSheets();
    const payload = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    const incoming = Array.isArray(payload.events) ? payload.events : (payload.action ? [payload] : []);

    const before = computeState(ev);
    const toAppend = [];
    const now = new Date().toISOString();

    for (let i = 0; i < incoming.length; i++) {
      const item = incoming[i] || {};
      const id = String(item.id || '').slice(0, 64);
      const action = String(item.action || '');
      if (!['add', 'undo', 'goal', 'reset'].includes(action)) continue;
      if (id && before.seenIds[id]) continue; // deduplicate retried offline events
      if (id) before.seenIds[id] = true;
      const day = String(item.day || '').slice(0, 10);
      const val = Number(item.value || (action === 'add' ? 1 : 0));
      toAppend.push([item.ts || now, id, action, day, val]);
    }

    if (toAppend.length) {
      ev.getRange(ev.getLastRow() + 1, 1, toAppend.length, 5).setValues(toAppend);
    }

    const after = computeState(ev);
    if (toAppend.length) updateDailySheet(daily, after.history, after.goal);

    return jsonOut({
      ok: true,
      applied: toAppend.length,
      total: after.total,
      history: after.history,
      goal: after.goal,
      updatedAt: now
    });
  } catch (err) {
    return jsonOut({ ok: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}
