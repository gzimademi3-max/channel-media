/** Kanal-Upload: nimmt fertige Shorts in Teilen an und gibt sie direkt an YouTube weiter (privat, mit Termin).
 *  Angenommen wird NUR, was mit Fingerabdruck (SHA-256) in unserer Liste steht. Titel, Kanal und Termin kommen immer aus der Liste, nie aus der Anfrage.
 *  NEU 23.12.2026: Warteschlange. Videos warten in Google Drive, stuendlich() laedt nur, was in den naechsten 36 Stunden dran ist. Aendern, verschieben, loeschen = Liste auf GitHub aendern.
 *  Schluessel liegen nur in den Skripteigenschaften dieses Google-Kontos und werden nie ausgegeben. */
const LISTE = 'https://raw.githubusercontent.com/gzimademi3-max/channel-media/main/lager/google.json';
const WARTE = 'https://raw.githubusercontent.com/gzimademi3-max/channel-media/main/lager/warteschlange.json';
const DRIVE = 'https://www.googleapis.com/drive/v3/files', DRIVE_HOCH = 'https://www.googleapis.com/upload/drive/v3/files/';
const API = 'https://www.googleapis.com/youtube/v3/';
const RECHTE = 'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly';
const MAX_KANAL = 4, MAX_TAG = 60, TEIL = 4 * 1024 * 1024;   // nie erhoehen (4 Uploads pro Kanal und Tag, 60 pro Tag total)
const FENSTER = 36 * 3600000, FRIST = 16 * 60000, LAUFZEIT = 270000;
const KANAELE = {
  trackball: 'UCnASDc5J1RAtXm_bVn5JZrQ', spotit: 'UCF4UKpF4u1TDZCXja3vHraw', pixelcut: 'UCkRwXIqoZJzXLHqkUIxhw0w', bounce: 'UCf9U-91tHvuGcuOvBdMDkHg', kingdom: 'UCHBmPuuYY5K4daP9Dsnub3Q',
  marble: 'UCWFNeaf9KJQKWXFCoTtKoUw', country: 'UC-P1e71G0tnRkaqv-8cliiQ', twopaths: 'UC_vKK5YxUjaxkOKzvqSsYPQ', whichismore: 'UCoDgQUHXeeBzixKeI-r_zNw', brainweather: 'UCRbxXM8ph4brORtp3FKD7XA', boltisles: 'UCyIfqsEKVcSQCaNwwCTlyFA',
  neverfull: 'UC5cQt2jFRVTyNV_9cgEzN1Q', onewontfit: 'UC89qunJKKP7agZ7LWXdO3uA', numberknows: 'UCel_x7zY--71uGv0g055kDA'
};
const P = () => PropertiesService.getScriptProperties();

/* ---------- Von Hand ausfuehren ---------- */

/** 1. Zeigt die Adresse, die in der Google-App als Weiterleitungs-URI eingetragen wird. */
function adresse_anzeigen() { Logger.log('Weiterleitungs-URI:\n' + ruecksprung_()); }

/** 2. Zeigt pro Kanal einen Link zum Verbinden (1 Stunde gueltig). */
function links_anzeigen() {
  if (!P().getProperty('CLIENT_ID') || !P().getProperty('CLIENT_SECRET')) throw new Error('Zuerst CLIENT_ID und CLIENT_SECRET in den Skripteigenschaften eintragen.');
  Object.keys(KANAELE).forEach(function (k) {
    const st = ScriptApp.newStateToken().withMethod('verbunden').withArgument('kanal', k).withTimeout(3600).createToken();
    const q = { client_id: P().getProperty('CLIENT_ID').trim(), redirect_uri: ruecksprung_(), response_type: 'code', access_type: 'offline', prompt: 'consent select_account', scope: RECHTE, state: st };
    Logger.log((P().getProperty('TOKEN_' + k) ? '[schon verbunden] ' : '[offen] ') + k + '\n' + 'https://accounts.google.com/o/oauth2/v2/auth?' + form_(q));
  });
}

function ruecksprung_() { return 'https://script.google.com/macros/d/' + ScriptApp.getScriptId() + '/usercallback'; }
function form_(o) { return Object.keys(o).map(function (k) { return k + '=' + encodeURIComponent(o[k]); }).join('&'); }

/** 3. NEU: einmal ausfuehren. Prueft Google Drive und startet den stuendlichen Lauf. Mehrfach ausfuehren schadet nicht. */
function einrichten() {
  const name = '00000000000000000000_0', probe = [0, 0, 0, 24, 102, 116, 121, 112, 105, 115, 111, 109, 0, 0, 2, 0, 105, 115, 111, 109, 105, 115, 111, 50];   // sieht aus wie ein Video: Drive aendert dann den Dateityp
  const id = drive_neu_(name); drive_inhalt_(id, probe);
  const da = drive_liste_()[name], ok = !!da && da.size === probe.length && drive_holen_(id).length === probe.length; drive_weg_(id);
  if (!ok) throw new Error('Google Drive: Test nicht bestanden');
  ScriptApp.getProjectTriggers().forEach(function (t) { if (t.getHandlerFunction() === 'stuendlich') ScriptApp.deleteTrigger(t); });
  ScriptApp.newTrigger('stuendlich').timeBased().everyHours(1).create();
  P().setProperty('EINGERICHTET', new Date().toISOString());
  Logger.log('✅ Fertig: Google Drive funktioniert, der stündliche Lauf ist eingeschaltet.');
}

/** Ruecksprung von Google nach dem Erlauben. Speichert nur, wenn es wirklich der richtige Kanal ist. */
function verbunden(e) {
  const k = e.parameter.kanal, seite = function (t) { return HtmlService.createHtmlOutput('<p style="font:20px sans-serif;padding:2em">' + t + '</p>'); };
  if (!KANAELE[k] || !e.parameter.code) return seite('Nicht verbunden. Bitte den Link nochmals öffnen.');
  const a = json_(UrlFetchApp.fetch('https://oauth2.googleapis.com/token', { method: 'post', muteHttpExceptions: true, payload: { code: e.parameter.code, client_id: P().getProperty('CLIENT_ID').trim(), client_secret: P().getProperty('CLIENT_SECRET').trim(), redirect_uri: ruecksprung_(), grant_type: 'authorization_code' } }));
  if (!a.refresh_token) return seite('Nicht verbunden: Google hat keinen Schlüssel geschickt (' + (a.error || 'unbekannt') + ').');
  if (('' + a.scope).indexOf('youtube.upload') < 0 || ('' + a.scope).indexOf('youtube.readonly') < 0) return seite('Nicht verbunden: Bitte den Link nochmals öffnen und <b>beide Häkchen</b> setzen.');
  const ich = json_(UrlFetchApp.fetch(API + 'channels?part=snippet&mine=true', { headers: { Authorization: 'Bearer ' + a.access_token }, muteHttpExceptions: true })).items || [];
  if (ich.length !== 1 || ich[0].id !== KANAELE[k]) return seite('Falscher Kanal gewählt. Für diesen Link bitte den Kanal <b>' + k + '</b> auswählen. Es wurde nichts gespeichert.');
  P().setProperty('TOKEN_' + k, a.refresh_token);
  return seite('✅ Fertig, <b>' + k + '</b> ist verbunden. Du kannst dieses Fenster schliessen.');
}

/* ---------- Web-App ---------- */

function doGet(e) {
  const a = { ok: true, version: 3, verbunden: Object.keys(KANAELE).filter(function (k) { return !!P().getProperty('TOKEN_' + k); }) };
  if (e && e.parameter && e.parameter.a === 'stand') {
    const p = P().getProperties(); a.eingerichtet = p.EINGERICHTET || null; a.lauf = p.LAUF || null; a.pause = p.PAUSE ? new Date(Number(p.PAUSE)).toISOString() : null; a.heute = zaehler_(); a.videos = {}; a.teile = {};
    Object.keys(p).forEach(function (k) { if (k.indexOf('W_') === 0) a.videos[k.slice(2)] = JSON.parse(p[k]); });
    try { const d = drive_liste_(); Object.keys(d).forEach(function (n) { a.teile[n] = d[n].size; }); } catch (x) { a.drive = ('' + x.message).slice(0, 200); }
  }
  return antwort_(a);
}

function doPost(e) {
  const sperre = LockService.getScriptLock();
  try {
    sperre.waitLock(120000);
    if (e.parameter.a === 'ablegen') return antwort_(ablegen_(e.parameter.id, Number(e.parameter.n), e.postData.contents));
    const j = eintrag_(e.parameter.id);
    return antwort_(e.parameter.a === 'start' ? start_(j) : e.parameter.a === 'teil' ? teil_(j, Number(e.parameter.n), e.postData.contents) : { ok: false, stand: 'FEHLER unbekannte Anfrage' });
  } catch (x) { return antwort_({ ok: false, stand: 'FEHLER ' + ('' + (x.message || x)).slice(0, 400) }); }
  finally { sperre.releaseLock(); }
}

function liste_(url) {
  const r = UrlFetchApp.fetch(url + '?t=' + Date.now(), { muteHttpExceptions: true });
  if (r.getResponseCode() !== 200) throw new Error('Liste nicht erreichbar (' + r.getResponseCode() + ')');
  const l = JSON.parse(r.getContentText()); if (!Array.isArray(l)) throw new Error('Liste ist kaputt');
  return l;
}

function eintrag_(id, url) {
  const j = liste_(url || LISTE).filter(function (x) { return x.id === id; })[0];
  if (!j) throw new Error('Video steht nicht in der Liste');
  if (!KANAELE[j.channel]) throw new Error('unbekannter Kanal');
  return j;
}

function anmelden_(k) {
  const t = P().getProperty('TOKEN_' + k); if (!t) throw new Error('Kanal ' + k + ' ist nicht verbunden');
  const a = json_(UrlFetchApp.fetch('https://oauth2.googleapis.com/token', { method: 'post', muteHttpExceptions: true, payload: { client_id: P().getProperty('CLIENT_ID').trim(), client_secret: P().getProperty('CLIENT_SECRET').trim(), refresh_token: t, grant_type: 'refresh_token' } }));
  if (!a.access_token) throw new Error('Anmeldung ' + k + ': ' + (a.error || 'unbekannt'));
  return { Authorization: 'Bearer ' + a.access_token };
}

function hole_(url, H) { const r = UrlFetchApp.fetch(url, { headers: H, muteHttpExceptions: true }); if (r.getResponseCode() !== 200) throw new Error('YouTube ' + r.getResponseCode() + ': ' + r.getContentText().slice(0, 200)); return JSON.parse(r.getContentText()); }

function start_(j) {
  const zeit = new Date(j.date).getTime(), jetzt = Date.now();
  if (!(zeit > jetzt + FRIST)) throw new Error('zu spaet');
  if (zeit > jetzt + 37 * 3600000) throw new Error('mehr als 37 Stunden voraus');   // Schutzregel: nie auf Vorrat zu YouTube
  if (!j.teile.length || Math.ceil(j.bytes / TEIL) !== j.teile.length) throw new Error('Teile passen nicht zur Groesse');
  const H = anmelden_(j.channel), ich = hole_(API + 'channels?part=contentDetails&mine=true', H).items || [];
  if (ich.length !== 1 || ich[0].id !== KANAELE[j.channel]) throw new Error('falscher Kanal verbunden');
  const l = hole_(API + 'playlistItems?part=contentDetails&maxResults=50&playlistId=' + ich[0].contentDetails.relatedPlaylists.uploads, H).items || [];
  const da = l.length ? hole_(API + 'videos?part=snippet,status&id=' + l.map(function (i) { return i.contentDetails.videoId; }).join(','), H).items : [];
  const wann = function (v) { return new Date(v.status.publishAt || v.snippet.publishedAt); };
  const alt = da.filter(function (v) { return v.snippet.title === j.title && Math.abs(wann(v).getTime() - zeit) < 3 * 86400000; })[0];
  if (alt) return { ok: true, stand: 'schon da', id: alt.id };
  if (da.filter(function (v) { return wann(v).toISOString().slice(0, 10) === j.date.slice(0, 10); }).length >= MAX_KANAL) throw new Error('Obergrenze ' + MAX_KANAL + ' pro Kanal und Tag');
  if (zaehler_() >= MAX_TAG) throw new Error('Obergrenze ' + MAX_TAG + ' Uploads pro Tag');
  if (zaehler_(0, j.channel) >= MAX_KANAL) throw new Error('Tagesgrenze ' + MAX_KANAL + ' Uploads fuer ' + j.channel);
  if (j.pruefen) return { ok: true, stand: 'bereit' };
  const meta = { snippet: { title: j.title, description: j.description, tags: j.tags || [], categoryId: j.category || '24', defaultLanguage: 'en' }, status: { privacyStatus: 'private', publishAt: j.date, selfDeclaredMadeForKids: false, embeddable: true } };
  const r = UrlFetchApp.fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', { method: 'post', contentType: 'application/json; charset=UTF-8', payload: JSON.stringify(meta), headers: Object.assign({ 'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': '' + j.bytes }, H), muteHttpExceptions: true });
  const h = r.getHeaders(), ort = h.Location || h.location;
  if (r.getResponseCode() !== 200 || !ort) throw new Error('YouTube ' + r.getResponseCode() + ': ' + r.getContentText().slice(0, 200));
  CacheService.getScriptCache().put('S_' + j.id, JSON.stringify({ ort: ort, n: 0 }), 3600);
  return { ok: true, stand: 'weiter' };
}

function teil_(j, n, text) { return stueck_(j, n, Utilities.base64Decode(text)); }

function stueck_(j, n, b) {
  const C = CacheService.getScriptCache(), s = JSON.parse(C.get('S_' + j.id) || 'null');
  if (!s) throw new Error('Upload nicht gestartet');
  if (n !== s.n) throw new Error('falscher Teil, erwartet ' + s.n);
  const von = n * TEIL, bis = von + b.length - 1;
  if (b.length !== Math.min(TEIL, j.bytes - von)) throw new Error('Teil hat falsche Groesse');
  if (sha_(b) !== j.teile[n]) throw new Error('Fingerabdruck passt nicht');
  const r = UrlFetchApp.fetch(s.ort, { method: 'put', contentType: 'video/mp4', payload: b, headers: { 'Content-Range': 'bytes ' + von + '-' + bis + '/' + j.bytes }, followRedirects: false, muteHttpExceptions: true }), c = r.getResponseCode();
  if (c === 308) { C.put('S_' + j.id, JSON.stringify({ ort: s.ort, n: n + 1 }), 3600); return { ok: true, stand: 'weiter' }; }
  C.remove('S_' + j.id);
  if (c !== 200 && c !== 201) throw new Error('YouTube ' + c + ': ' + r.getContentText().slice(0, 200));
  zaehler_(1); zaehler_(1, j.channel);
  const v = JSON.parse(r.getContentText());
  return v.status.privacyStatus === 'private' && v.status.publishAt ? { ok: true, stand: 'hochgeladen', id: v.id } : { ok: false, stand: 'FEHLER Termin nicht gesetzt', id: v.id };
}

/* ---------- Warteschlange ---------- */

/** Nimmt ein Teilstueck an und legt es in Google Drive ab. Angenommen wird nur, was mit Fingerabdruck in der Liste steht. */
function ablegen_(id, n, text) {
  const j = eintrag_(id, WARTE);
  if (!(n >= 0 && n < j.teile.length)) throw new Error('Teil gibt es nicht');
  const name = id + '_' + n, soll = Math.min(TEIL, j.bytes - n * TEIL), da = drive_liste_()[name];
  if (da && da.size === soll) return { ok: true, stand: 'liegt bereit' };
  const b = Utilities.base64Decode(text);
  if (b.length !== soll) throw new Error('Teil hat falsche Groesse');
  if (sha_(b) !== j.teile[n]) throw new Error('Fingerabdruck passt nicht');
  if (da) drive_weg_(da.id);
  drive_inhalt_(drive_neu_(name), b);
  return { ok: true, stand: 'abgelegt' };
}

/** Laeuft jede Stunde von selbst: laedt hoch, was in den naechsten 36 Stunden erscheint. */
function stuendlich() {
  const sperre = LockService.getUserLock(); if (!sperre.tryLock(1000)) return;
  const anfang = Date.now();
  try {
    P().setProperty('LAUF', new Date().toISOString());
    const L = liste_(WARTE).sort(function (a, b) { return a.date < b.date ? -1 : 1; }), teile = drive_liste_();
    if (Number(P().getProperty('PAUSE') || 0) < anfang) {
      for (let i = 0; i < L.length; i++) {
        const j = L[i], zeit = new Date(j.date).getTime(), V = JSON.parse(P().getProperty('W_' + j.id) || '{}'), W = V.stand === 'oben' || V.termin === j.date ? V : {};
        if (zeit > Date.now() + FENSTER) break;
        if (Date.now() - anfang > LAUFZEIT) break;
        if (W.stand === 'oben' || W.stand === 'zu spaet') continue;
        if (zeit <= Date.now() + FRIST) { merken_(j, { stand: 'zu spaet', fehler: W.fehler }); continue; }
        if (Number(P().getProperty('PAUSE_' + j.channel) || 0) > Date.now()) continue;
        if (zaehler_() >= MAX_TAG) break;
        if (zaehler_(0, j.channel) >= MAX_KANAL) continue;
        if (!vollstaendig_(j, teile)) { merken_(j, { stand: 'wartet', fehler: 'Video fehlt in Drive' }); continue; }
        try {
          if (!KANAELE[j.channel]) throw new Error('unbekannter Kanal');
          let a = start_(j);
          for (let n = 0; n < j.teile.length && a.stand === 'weiter'; n++) a = stueck_(j, n, drive_holen_(teile[j.id + '_' + n].id));
          if (a.stand !== 'hochgeladen' && a.stand !== 'schon da') { if (a.id) { merken_(j, { stand: 'oben', video: a.id, fehler: a.stand }); continue; } throw new Error(a.stand); }
          merken_(j, { stand: 'oben', video: a.id });
          for (let n = 0; n < j.teile.length; n++) { drive_weg_(teile[j.id + '_' + n].id); delete teile[j.id + '_' + n]; }
        } catch (x) {
          const t = '' + (x.message || x); merken_(j, { stand: 'wartet', fehler: t.slice(0, 250) });
          if (/YouTube 429|quotaExceeded|rateLimitExceeded/.test(t)) { P().setProperty('PAUSE', '' + morgen_()); break; }          // Tageslimit des Google-Projekts: alles wartet bis morgen
          if (/exceeded the number|uploadLimitExceeded/.test(t)) P().setProperty('PAUSE_' + j.channel, '' + (Date.now() + 12 * 3600000));   // Limit eines Kanals: nur dieser wartet
        }
      }
    }
    aufraeumen_(L, teile);
  } finally { sperre.releaseLock(); }
}

function vollstaendig_(j, teile) { return j.teile.length > 0 && j.teile.every(function (_, n) { const d = teile[j.id + '_' + n]; return d && d.size === Math.min(TEIL, j.bytes - n * TEIL); }); }
function merken_(j, w) { w.kanal = j.channel; w.termin = j.date; w.am = new Date().toISOString(); P().setProperty('W_' + j.id, JSON.stringify(w)); }
/** 10 Minuten nach der naechsten Mitternacht in Kalifornien (dann setzt YouTube das Tageslimit zurueck). */
function morgen_() { const u = Utilities.formatDate(new Date(), 'America/Los_Angeles', 'HH:mm:ss').split(':'); return Date.now() + 86400000 - (u[0] * 3600 + u[1] * 60 + Number(u[2])) * 1000 + 600000; }

/** Loescht nur eigene Teilstuecke, die seit ueber einem Tag zu keinem Eintrag mehr gehoeren, und alte Vermerke. */
function aufraeumen_(L, teile) {
  const soll = {}; L.forEach(function (j) { soll[j.id] = true; });
  Object.keys(teile).forEach(function (n) { if (!soll[n.split('_')[0]] && Date.now() - teile[n].seit > 86400000) drive_weg_(teile[n].id); });
  const p = P().getProperties(); Object.keys(p).forEach(function (k) { if (k.indexOf('W_') === 0 && !soll[k.slice(2)] && Date.now() - new Date(JSON.parse(p[k]).am).getTime() > 3 * 86400000) P().deleteProperty(k); });
}

/* ---------- Google Drive (Recht drive.file: nur Dateien, die dieses Programm selbst angelegt hat) ---------- */

function drive_(url, o) {
  o = o || {}; o.muteHttpExceptions = true; o.headers = Object.assign({ Authorization: 'Bearer ' + ScriptApp.getOAuthToken() }, o.headers || {});
  const r = UrlFetchApp.fetch(url, o), c = r.getResponseCode();
  if (c < 200 || c > 299) throw new Error('Google Drive ' + c + ': ' + r.getContentText().slice(0, 300));
  return r;
}
function drive_liste_() {
  const a = {}; let seite = '';
  do {
    const d = JSON.parse(drive_(DRIVE + '?pageSize=1000&fields=' + encodeURIComponent('nextPageToken,files(id,name,size,createdTime)') + '&q=' + encodeURIComponent("trashed = false and mimeType != 'application/vnd.google-apps.folder'") + (seite ? '&pageToken=' + encodeURIComponent(seite) : '')).getContentText());
    d.files.forEach(function (f) { if (/^[0-9a-f]{20}_[0-9]+$/.test(f.name)) a[f.name] = { id: f.id, size: Number(f.size || 0), seit: new Date(f.createdTime).getTime() }; }); seite = d.nextPageToken;
  } while (seite);
  return a;
}
function drive_ordner_() {
  const alt = P().getProperty('ORDNER');
  if (alt) { try { if (!JSON.parse(drive_(DRIVE + '/' + alt + '?fields=trashed').getContentText()).trashed) return alt; } catch (x) { if (('' + x.message).indexOf('Google Drive 404') !== 0) throw x; } }
  const id = JSON.parse(drive_(DRIVE + '?fields=id', { method: 'post', contentType: 'application/json', payload: JSON.stringify({ name: 'YouTube-Warteschlange (nicht ändern)', mimeType: 'application/vnd.google-apps.folder' }) }).getContentText()).id;
  P().setProperty('ORDNER', id); return id;
}
function drive_neu_(name) { return JSON.parse(drive_(DRIVE + '?fields=id', { method: 'post', contentType: 'application/json', payload: JSON.stringify({ name: name, parents: [drive_ordner_()], mimeType: 'application/octet-stream' }) }).getContentText()).id; }
function drive_inhalt_(id, b) { drive_(DRIVE_HOCH + id + '?uploadType=media', { method: 'patch', contentType: 'application/octet-stream', payload: b }); }
function drive_holen_(id) { return drive_(DRIVE + '/' + id + '?alt=media').getContent(); }
function drive_weg_(id) { drive_(DRIVE + '/' + id, { method: 'delete' }); }

/** Uploads am laufenden YouTube-Tag (Mitternacht Kalifornien). */
function zaehler_(plus, kanal) {
  const name = 'ZAEHLER' + (kanal ? '_' + kanal : '');
  const t = Utilities.formatDate(new Date(), 'America/Los_Angeles', 'yyyy-MM-dd'), a = (P().getProperty(name) || '').split('|'), n = (a[0] === t ? Number(a[1]) : 0) + (plus || 0);
  if (plus) P().setProperty(name, t + '|' + n);
  return n;
}
function sha_(b) { return Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, b).map(function (x) { return ((x + 256) % 256).toString(16).padStart(2, '0'); }).join(''); }
function json_(r) { try { return JSON.parse(r.getContentText()); } catch (x) { return {}; } }
function antwort_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
