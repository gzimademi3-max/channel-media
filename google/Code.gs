/** Kanal-Upload: nimmt fertige Shorts in Teilen an und gibt sie direkt an YouTube weiter (privat, mit Termin).
 *  Angenommen wird NUR, was mit Fingerabdruck (SHA-256) in unserer Liste steht. Titel, Kanal und Termin kommen immer aus der Liste, nie aus der Anfrage.
 *  Schluessel liegen nur in den Skripteigenschaften dieses Google-Kontos und werden nie ausgegeben. */
const LISTE = 'https://raw.githubusercontent.com/gzimademi3-max/channel-media/main/lager/google.json';
const API = 'https://www.googleapis.com/youtube/v3/';
const RECHTE = 'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly';
const MAX_KANAL = 4, MAX_TAG = 90, TEIL = 4 * 1024 * 1024;   // nie erhoehen
const KANAELE = {
  trackball: 'UCnASDc5J1RAtXm_bVn5JZrQ', spotit: 'UCF4UKpF4u1TDZCXja3vHraw', pixelcut: 'UCkRwXIqoZJzXLHqkUIxhw0w', bounce: 'UCf9U-91tHvuGcuOvBdMDkHg', kingdom: 'UCHBmPuuYY5K4daP9Dsnub3Q',
  marble: 'UCWFNeaf9KJQKWXFCoTtKoUw', country: 'UC-P1e71G0tnRkaqv-8cliiQ', twopaths: 'UC_vKK5YxUjaxkOKzvqSsYPQ', whichismore: 'UCoDgQUHXeeBzixKeI-r_zNw', brainweather: 'UCRbxXM8ph4brORtp3FKD7XA'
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

function doGet() { return antwort_({ ok: true, verbunden: Object.keys(KANAELE).filter(function (k) { return !!P().getProperty('TOKEN_' + k); }) }); }

function doPost(e) {
  const sperre = LockService.getScriptLock();
  try {
    sperre.waitLock(120000);
    const j = eintrag_(e.parameter.id);
    return antwort_(e.parameter.a === 'start' ? start_(j) : e.parameter.a === 'teil' ? teil_(j, Number(e.parameter.n), e.postData.contents) : { ok: false, stand: 'FEHLER unbekannte Anfrage' });
  } catch (x) { return antwort_({ ok: false, stand: 'FEHLER ' + ('' + (x.message || x)).slice(0, 400) }); }
  finally { sperre.releaseLock(); }
}

function eintrag_(id) {
  const r = UrlFetchApp.fetch(LISTE + '?t=' + Date.now(), { muteHttpExceptions: true });
  if (r.getResponseCode() !== 200) throw new Error('Liste nicht erreichbar (' + r.getResponseCode() + ')');
  const j = JSON.parse(r.getContentText()).filter(function (x) { return x.id === id; })[0];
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
  if (!(zeit > jetzt + 16 * 60000)) throw new Error('zu spaet');
  if (zeit > jetzt + 14 * 86400000) throw new Error('mehr als 14 Tage voraus');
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
  if (j.pruefen) return { ok: true, stand: 'bereit' };
  const meta = { snippet: { title: j.title, description: j.description, tags: j.tags || [], categoryId: j.category || '24', defaultLanguage: 'en' }, status: { privacyStatus: 'private', publishAt: j.date, selfDeclaredMadeForKids: false, embeddable: true } };
  const r = UrlFetchApp.fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', { method: 'post', contentType: 'application/json; charset=UTF-8', payload: JSON.stringify(meta), headers: Object.assign({ 'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': '' + j.bytes }, H), muteHttpExceptions: true });
  const h = r.getHeaders(), ort = h.Location || h.location;
  if (r.getResponseCode() !== 200 || !ort) throw new Error('YouTube ' + r.getResponseCode() + ': ' + r.getContentText().slice(0, 200));
  CacheService.getScriptCache().put('S_' + j.id, JSON.stringify({ ort: ort, n: 0 }), 3600);
  return { ok: true, stand: 'weiter' };
}

function teil_(j, n, text) {
  const C = CacheService.getScriptCache(), s = JSON.parse(C.get('S_' + j.id) || 'null');
  if (!s) throw new Error('Upload nicht gestartet');
  if (n !== s.n) throw new Error('falscher Teil, erwartet ' + s.n);
  const b = Utilities.base64Decode(text), von = n * TEIL, bis = von + b.length - 1;
  if (b.length !== Math.min(TEIL, j.bytes - von)) throw new Error('Teil hat falsche Groesse');
  if (sha_(b) !== j.teile[n]) throw new Error('Fingerabdruck passt nicht');
  const r = UrlFetchApp.fetch(s.ort, { method: 'put', contentType: 'video/mp4', payload: b, headers: { 'Content-Range': 'bytes ' + von + '-' + bis + '/' + j.bytes }, followRedirects: false, muteHttpExceptions: true }), c = r.getResponseCode();
  if (c === 308) { C.put('S_' + j.id, JSON.stringify({ ort: s.ort, n: n + 1 }), 3600); return { ok: true, stand: 'weiter' }; }
  C.remove('S_' + j.id);
  if (c !== 200 && c !== 201) throw new Error('YouTube ' + c + ': ' + r.getContentText().slice(0, 200));
  zaehler_(1);
  const v = JSON.parse(r.getContentText());
  return v.status.privacyStatus === 'private' && v.status.publishAt ? { ok: true, stand: 'hochgeladen', id: v.id } : { ok: false, stand: 'FEHLER Termin nicht gesetzt', id: v.id };
}

/** Uploads am laufenden YouTube-Tag (Mitternacht Kalifornien). */
function zaehler_(plus) {
  const t = Utilities.formatDate(new Date(), 'America/Los_Angeles', 'yyyy-MM-dd'), a = (P().getProperty('ZAEHLER') || '').split('|'), n = (a[0] === t ? Number(a[1]) : 0) + (plus || 0);
  if (plus) P().setProperty('ZAEHLER', t + '|' + n);
  return n;
}
function sha_(b) { return Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, b).map(function (x) { return ((x + 256) % 256).toString(16).padStart(2, '0'); }).join(''); }
function json_(r) { try { return JSON.parse(r.getContentText()); } catch (x) { return {}; } }
function antwort_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
