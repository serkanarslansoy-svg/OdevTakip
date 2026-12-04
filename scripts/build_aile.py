#!/usr/bin/env python3
"""Ödev Avcısı -> Ödev Avcısı · Aile (boş, çok çocuklu, bağlantısız) dönüştürücü.
Kullanım: python3 build_aile.py <kaynak index.html> <hedef aile/index.html>"""
import re
import sys

src_path, dst_path = sys.argv[1], sys.argv[2]
s = open(src_path, encoding="utf-8").read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, f"{n} kez bulundu (beklenen {count}): {old[:100]!r}"
    s = s.replace(old, new)


def cut(start, end, new="", keep_end=True):
    """start'tan end'e kadar olan bölümü new ile değiştir (end korunur)."""
    global s
    assert s.count(start) == 1, f"başlangıç yok/çok: {start[:80]!r}"
    i = s.index(start)
    j = s.index(end, i)
    s = s[:i] + new + (s[j:] if keep_end else s[j + len(end):])


def segment(start, end):
    i = s.index(start)
    j = s.index(end, i)
    return s[i:j]


# ---------------------------------------------------------------- <head> ---
rep("<title>Ödev Avcısı</title>", "<title>Ödev Avcısı · Aile</title>")
for lib in ("app", "database", "auth"):
    rep(f'<script src="https://www.gstatic.com/firebasejs/10.12.2/firebase-{lib}-compat.js"></script>\n', "")

# ---------------------------------------------------------------- header ---
cut('        <div id="sync-dot"', '        <div class="inline-flex items-center p-0.5 rounded-full bg-surface-container-low')
rep('''<button id="role-student" onclick="switchRole('student')" class="px-2.5 py-1.5 rounded-full text-[12px] font-extrabold transition-all flex items-center gap-1"><img src="" class="w-5 h-5 rounded-full object-cover" alt="Rüzgar">Ruz</button>''',
    '''<button id="role-student" onclick="switchRole('student')" class="px-2.5 py-1.5 rounded-full text-[12px] font-extrabold transition-all flex items-center gap-1" title="Profil değiştir"><img src="" class="w-5 h-5 rounded-full object-cover" alt=""><span id="role-student-name" class="max-w-[84px] truncate">Çocuk</span></button>''')
rep('''<img src="" class="w-5 h-5 rounded-full object-cover" alt="Serkan">Veli</button>''',
    '''<img src="" class="w-5 h-5 rounded-full object-cover" alt=""><span id="role-parent-name" class="max-w-[72px] truncate">Veli</span></button>''')
rep('''   ÖDEV AVCISI — tek dosya uygulama
   Öğrenci (Ruz) + Veli (Komutan) modu, XP/Seri/Rozet,
   Sınav Boss Alarmları, localStorage + Firebase Realtime Sync''',
    '''   ÖDEV AVCISI · AİLE — tek dosya uygulama (boş, çok çocuklu sürüm)
   Birden fazla çocuk (her birinin ayrı görev/sınav/XP verisi) + Veli (Komutan) modu,
   XP/Seri/Rozet, Sınav Boss Alarmları. Dış bağlantı YOK: veriler yalnızca bu cihazda
   (localStorage). Ana uygulamadan (../index.html) türetildi.''')

# ---------------------------------------------------------------- avatarlar ---
i = s.index("const AVATAR_SERKAN = ")
j = s.index("const avatarFor = role => role === 'parent' ? AVATAR_SERKAN : AVATAR_RUZ;")
j = s.index("\n", j) + 1
s = s[:i] + r"""/* ---------- Avatarlar: fotoğraf yok, emoji + renk ---------- */
const AVATAR_EMOJIS = ['🦄','🐱','🐰','🦋','🌸','🐼','🦊','🐨','🌈','🎀','🐬','🍓','⭐','🌙','👑','🐣','🎨','🐧'];
const AVATAR_COLORS = ['#ff7eb6','#b77cff','#ffb38f','#7fd8c4','#ffd36e','#ff9ee8'];
function emojiAvatar(emoji, color){
  const svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="32" fill="' + color + '" fill-opacity="0.28"/>' +
    '<text x="32" y="43" font-size="32" text-anchor="middle" font-family="Apple Color Emoji,Segoe UI Emoji,Noto Color Emoji,sans-serif">' + emoji + '</text></svg>';
  return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
}
const PARENT_AVATAR = emojiAvatar('🛡️', '#fe6b00');
function childAvatar(c){ c = c || activeChild(); return emojiAvatar(c.avatar || '🦊', c.color || '#00ff88'); }
const avatarFor = role => role === 'parent' ? PARENT_AVATAR : childAvatar();
/* Türkçe ekler: "Ali'nin", "Can'ın", "Çocuk 1'in" / "Ali'ye", "Can'a". */
function trSon(name){
  const s = String(name || '').trim().toLocaleLowerCase('tr-TR');
  const DIG = { '0':'sıfır','1':'bir','2':'iki','3':'üç','4':'dört','5':'beş','6':'altı','7':'yedi','8':'sekiz','9':'dokuz' };
  const w = /\d$/.test(s) ? DIG[s.slice(-1)] : s;
  const vs = w.match(/[aeıioöuü]/g) || [];
  return { last: vs.length ? vs[vs.length - 1] : 'e', endsVowel: /[aeıioöuü]$/.test(w) };
}
function kimin(name){
  const n = String(name || '').trim(); if (!n) return 'Çocuğun';
  const t = trSon(n);
  return n + "'" + (t.endsVowel ? 'n' : '') + ({ a:'ı', ı:'ı', e:'i', i:'i', o:'u', u:'u', ö:'ü', ü:'ü' }[t.last] || 'i') + 'n';
}
function kime(name){
  const n = String(name || '').trim(); if (!n) return 'Çocuğa';
  const t = trSon(n);
  return n + "'" + (t.endsVowel ? 'y' : '') + ('aıou'.includes(t.last) ? 'a' : 'e');
}
""" + s[j:]

# ---------------------------------------------------------------- boş veri ---
cut("/* Gerçek okul programı: 6 ders/gün", "const LEVEL_TITLES = ",
    "/* Boş sürüm: hazır okul programı, ödev ve sınav yok; veli kendisi ekler. */\nfunction realSchedule(){ return []; }\n")
cut("/* Gerçek ödev listesi (compiti)", "/* ---------- Varsayılan Veri ---------- */",
    "function realTasks(){ return []; }\nfunction realExams(){ return []; }\n\n")
rep("    student: { name:'Rüzgar', nickname:'Ruz', grade:'Terza Media' },",
    "    student: { name:'Çocuk 1', nickname:'Çocuk 1', grade:'' },")
rep("  s.student = s.student || { name:'Rüzgar', nickname:'Ruz', grade:'Terza Media' };",
    "  s.student = s.student || { name:'Çocuk', nickname:'Çocuk', grade:'' };")
rep("  s.argoInbox = s.argoInbox || {}; s.argoSeen = s.argoSeen || {};\n"
    "  s.argoGrades = s.argoGrades || {}; s.argoGradeIgnored = s.argoGradeIgnored || {};\n", "")

rep("settings: { pinHash: hashPin('1234'), pinDefault: true, notify:false, firebase:null }",
    "settings: { pinHash: hashPin('1234'), pinDefault: true, notify:false }")
rep("s.settings = Object.assign({ notify:false, firebase:null }, s.settings || {});",
    "s.settings = Object.assign({ notify:false }, s.settings || {});")

# Ödül mağazası kızlar için (konsol yerine tablet vb.); liste defaultRewards() içinde.
cut("    rewards: [\n      { id: uid(), title:'Sevdiği Atıştırmalığı Seç'", "    redemptions: [],", "    rewards: defaultRewards(),\n")
rep('placeholder="Örn: 1 Saat Oyun Konsolu"', 'placeholder="Örn: 1 Saat Tablet"')

# ---------------------------------------------------------------- aile durumu ---
cut("/* ---------- Durum (State) ---------- */", "function migrate(s){", r"""/* ---------- Durum (State): aile = ortak veli ayarları + birden fazla çocuk ----------
   Her çocuğun verisi (görevler, sınavlar, XP, altın, ödüller, program...) ayrı bir nesnedir.
   `state` her an SEÇİLİ çocuğun nesnesini gösterir; bütün ekranlar `state` ile çalışır.
   Veli ayarları (PIN, bildirim) tüm çocuklarda ortaktır: `family.settings`. */
const LS_KEY = 'odevAvciAileV1';      // ana uygulamanın anahtarlarından farklı (aynı sitede çakışmasın)
const LS_UI  = 'odevAvciAileUIV1';
const MAX_CHILDREN = 6;
/* Bu aile için varsayılan isimler (Ayarlar → Aile Üyeleri'nden değiştirilebilir).   (loadFamily'den önce tanımlı olmalı) */
const DEFAULT_CHILD_NAMES = ['Bilge', 'Beyza', 'Beren'];
const DEFAULT_PARENT_NAME = 'Özgür';
/* Kızlar için varsayılan ödül mağazası (her çocuğun kendi kopyası; Ödül ekranından düzenlenir). */
function defaultRewards(){
  return [
    ['Sevdiği Atıştırmalığı Seç', 15, '🍫'], ['30 Dakika Ek Tablet', 20, '📱'], ['1 Saat Tablet Keyfi', 30, '📺'],
    ['Oje & Mini Manikür', 35, '💅'], ['Akşam Yemeğini Sen Seç', 40, '🍔'], ['Gece Kuşu: Hafta sonu 1 saat geç yatma', 50, '🌙'],
    ['Birlikte Kek / Kurabiye Yapalım', 55, '🧁'], ['Yeni Boyama / El İşi Seti', 60, '🎨'], ['Pizza Gecesi', 75, '🍕'],
    ['Kırtasiye Alışverişi (defter, kalem, çıkartma)', 80, '🛍️'], ['Sinema Gecesi', 100, '🎬'], ['Arkadaşınla Pijama Partisi', 120, '👯'],
    ['Lunapark / Eğlence Günü', 150, '🎡'], ['Büyük Ödül', 200, '🎁']
  ].map(([title, cost, icon]) => ({ id: uid(), title, cost, icon, active: true }));
}
/* İlk sürümün (ana uygulamadan gelen) varsayılan ödül listesi: hiç değiştirilmemişse yenisiyle değişir. */
const OLD_DEFAULT_REWARDS = ['Sevdiği Atıştırmalığı Seç', '30 Dakika Ek Oyun', '1 Saat Oyun Konsolu', 'Akşam Yemeğini Seç',
  'Gece Kuşu: Hafta sonu 1 saat geç yatma', 'Hype Günü', 'Pizza Gecesi', 'Sinema Gecesi', 'Sushi Günü', 'Sürpriz Aktivite', 'Büyük Ödül'];
let family = loadFamily();
let state = activeChild().data;
let ui = loadUI();
syncSubjects();

function newChild(n, name){
  const data = seedState();
  name = name || DEFAULT_CHILD_NAMES[n - 1] || ('Çocuk ' + n);
  data.student = { name, nickname: name, grade: '' };
  ensureSubjects(data);
  return { id: uid(), avatar: AVATAR_EMOJIS[(n - 1) % AVATAR_EMOJIS.length], color: AVATAR_COLORS[(n - 1) % AVATAR_COLORS.length], data };
}
function seedFamily(){
  return { version: 1, settings: { pinHash: hashPin('1234'), pinDefault: true, notify: false }, activeId: null,
    parentName: DEFAULT_PARENT_NAME, children: [newChild(1), newChild(2), newChild(3)] };
}
function normalizeFamily(f){
  f.version = 1;
  f.parentName = String(f.parentName || '').trim() || DEFAULT_PARENT_NAME;
  f.settings = Object.assign({ pinHash: hashPin('1234'), pinDefault: true, notify: false }, f.settings || {});
  delete f.settings['fire' + 'base'];  // ana uygulamadan gelen yedekteki bulut ayarı
  f.children = (f.children || []).filter(c => c && c.data && typeof c.data === 'object').slice(0, MAX_CHILDREN);
  if (!f.children.length) f.children = [newChild(1)];
  f.children.forEach((c, i) => {
    c.id = c.id || uid();
    c.avatar = c.avatar || AVATAR_EMOJIS[i % AVATAR_EMOJIS.length];
    /* İlk sürümün varsayılan avatarları (adı hiç değiştirilmemiş çocuklarda) yenileriyle değişir. */
    if (['🦊','🐼','🦁'][i] === c.avatar && /^Çocuk \d+$/.test((c.data.student || {}).name || '')) c.avatar = AVATAR_EMOJIS[i];
    c.color = AVATAR_COLORS[i % AVATAR_COLORS.length];   // renk sıradan gelir (palet değişince eskiler kalmasın)
    /* Adı hiç değiştirilmemiş ("Çocuk 1/2/3") profiller varsayılan isimleri alır. */
    const st = c.data.student || {};
    if (DEFAULT_CHILD_NAMES[i] && /^Çocuk \d+$/.test(st.name || '') && (!st.nickname || st.nickname === st.name)) {
      c.data.student = Object.assign({}, st, { name: DEFAULT_CHILD_NAMES[i], nickname: DEFAULT_CHILD_NAMES[i] });
    }
    c.data = ensureSubjects(migrate(c.data));
    const rw = c.data.rewards || [];
    if (rw.length === OLD_DEFAULT_REWARDS.length && rw.every(r => OLD_DEFAULT_REWARDS.includes(r.title))) c.data.rewards = defaultRewards();
    c.data.settings = f.settings;   // ortak nesne: PIN değişince tüm çocuklarda geçerli
  });
  if (!f.children.some(c => c.id === f.activeId)) f.activeId = f.children[0].id;
  return f;
}
function loadFamily(){
  let f = null;
  try { const raw = localStorage.getItem(LS_KEY); if (raw) f = JSON.parse(raw); } catch(e) {}
  const fresh = !f || !Array.isArray(f.children);
  f = normalizeFamily(fresh ? seedFamily() : f);
  if (fresh) saveFamily(f);
  return f;
}
/* Kayıtta ayarlar bir kez (family.settings) tutulur; çocuk verilerine kopyalanmaz. */
function familyJSON(f, space){
  return JSON.stringify(Object.assign({}, f, {
    children: f.children.map(c => Object.assign({}, c, { data: Object.assign({}, c.data, { settings: undefined }) }))
  }), null, space);
}
function saveFamily(f){ try { localStorage.setItem(LS_KEY, familyJSON(f)); } catch(e) {} }
function activeChild(){ return family.children.find(c => c.id === family.activeId) || family.children[0]; }
function childById(id){ return family.children.find(c => c.id === id); }
function childName(c){ return String(c.data.student.nickname || c.data.student.name || 'Çocuk').trim(); }
function setActiveChild(id){ const c = childById(id); if (!c) return false; family.activeId = c.id; state = c.data; syncSubjects(); save(); return true; }
/* fn'i geçici olarak başka bir çocuğun verisiyle çalıştırır (özetler, otomatik kontroller). */
function withChild(c, fn){ const prev = state; state = c.data; try { return fn(); } finally { state = prev; } }
""")
rep("function save(){\n  localStorage.setItem(LS_KEY, JSON.stringify(state));\n  if (FB.connected && FB.ready && !FB.applyingRemote) fbPush();\n}",
    "function save(){ saveFamily(family); }")

# ---------------------------------------------------------------- Firebase yok ---
cut("/* ---------- Firebase Senkron ---------- */", "/* ---------- Seviye / Rozet / Seri ---------- */", """/* ---------- Bulut bağlantısı yok ----------
   Bu aile sürümünde hiçbir dış bağlantı (bulut senkronu, okul sistemi) yok: veriler yalnızca bu cihazda
   (localStorage). Yedek: Ayarlar → Dışa Aktar / İçe Aktar. */
const FB = { connected: false, ready: false };
function setSyncUI(){}

""")

# ---------------------------------------------------------------- çocuğa göre dersler ---
# Her çocuk kendi derslerini seçer (farklı sınıflar, farklı dersler). SUBJECTS seçili çocuğun
# derslerini gösteren bir görünümdür: listeler yalnızca seçili dersleri, SUBJECTS[k] her dersi bulur.
cut("const SUBJECTS = {", "/* Eski anahtar -> yeni ders anahtarı eşlemesi", r"""/* Ders kataloğu: her çocuk bunlardan kendi derslerini seçer (Ayarlar → Dersler) ve kendi dersini ekleyebilir.
   Anahtarlar kalıcıdır (görev/sınav kayıtlarında geçer). "tur/sos/fen/din" eski veri eşlemesinde (SUBJECT_MAP)
   kullanıldığından yeni derslerde KULLANILMAZ. */
const SUBJECT_CATALOG = {
  trk:{ name:'Türkçe', icon:'spellcheck' },               edb:{ name:'Türk Dili ve Edebiyatı', icon:'import_contacts' },
  mat:{ name:'Matematik', icon:'calculate' },             hay:{ name:'Hayat Bilgisi', icon:'eco' },
  sci:{ name:'Fen Bilimleri', icon:'science' },           fiz:{ name:'Fizik', icon:'rocket_launch' },
  kim:{ name:'Kimya', icon:'experiment' },                biy:{ name:'Biyoloji', icon:'genetics' },
  sbl:{ name:'Sosyal Bilgiler', icon:'groups' },          ink:{ name:'T.C. İnkılap Tarihi', icon:'flag' },
  sto:{ name:'Tarih', icon:'history_edu' },               geo:{ name:'Coğrafya', icon:'public' },
  fel:{ name:'Felsefe', icon:'psychology' },              ing:{ name:'İngilizce', icon:'language' },
  alm:{ name:'Almanca', icon:'translate' },               fra:{ name:'Fransızca', icon:'translate' },
  ita:{ name:'İtalyanca', icon:'menu_book' },             rel:{ name:'Din Kültürü', icon:'auto_stories' },
  art:{ name:'Görsel Sanatlar', icon:'palette' },         mus:{ name:'Müzik', icon:'music_note' },
  gym:{ name:'Beden Eğitimi', icon:'sports_soccer' },     tec:{ name:'Teknoloji ve Tasarım', icon:'precision_manufacturing' },
  bil:{ name:'Bilişim Teknolojileri', icon:'computer' },  oku:{ name:'Okuma / Kitap', icon:'local_library' }
};
Object.keys(SUBJECT_CATALOG).forEach(k => { SUBJECT_CATALOG[k].it = SUBJECT_CATALOG[k].name; });
const SUBJECT_PRESETS = [
  { id:'ilk13', label:'İlkokul 1–3',  keys:['trk','mat','hay','ing','art','mus','gym'] },
  { id:'ilk4',  label:'4. Sınıf',     keys:['trk','mat','sci','sbl','ing','rel','art','mus','gym'] },
  { id:'orta',  label:'Ortaokul 5–7', keys:['trk','mat','sci','sbl','ing','rel','art','mus','gym','tec','bil'] },
  { id:'sek8',  label:'8. Sınıf',     keys:['trk','mat','sci','ink','ing','rel','art','mus','gym','tec'] },
  { id:'lise',  label:'Lise',         keys:['edb','mat','fiz','kim','biy','sto','geo','fel','ing','rel','gym'] }
];
const DEFAULT_SUBJECT_KEYS = SUBJECT_PRESETS[1].keys;
/* SUBJECTS her an SEÇİLİ çocuğun derslerini gösterir: Object.keys(SUBJECTS) yalnızca o çocuğun seçili
   derslerini verir (açılır listeler, filtreler); SUBJECTS[k] ise katalogdaki ya da çocuğun eklediği her
   dersi bulur (sonradan kaldırılmış bir dersteki eski görevler de düzgün görünür). */
let SUBJECTS = SUBJECT_CATALOG;
function subjectLookup(d){ return Object.assign({}, SUBJECT_CATALOG, (d && d.customSubjects) || {}); }
function subjectView(d){
  const lookup = subjectLookup(d);
  const keys = ((d && d.subjectKeys) || DEFAULT_SUBJECT_KEYS).filter(k => lookup[k]);
  return new Proxy({}, {
    get: (t, k) => typeof k === 'string' ? lookup[k] : undefined,
    has: (t, k) => k in lookup,
    ownKeys: () => keys.slice(),
    getOwnPropertyDescriptor: (t, k) => keys.includes(k) ? { value: lookup[k], enumerable: true, configurable: true, writable: false } : undefined
  });
}
function syncSubjects(){ SUBJECTS = subjectView(state); }
/* Ders ayarı olmayan çocuk verisine varsayılan dersler + görev/sınavlarda kullanılanlar. */
function ensureSubjects(d){
  d.customSubjects = d.customSubjects || {};
  Object.keys(d.customSubjects).forEach(k => { const c = d.customSubjects[k]; c.it = c.it || c.name; c.icon = c.icon || 'school'; });
  if (!Array.isArray(d.subjectKeys) || !d.subjectKeys.length) {
    const used = new Set([].concat((d.tasks || []).map(t => t.subject), (d.exams || []).map(e => e.subject)));
    d.subjectKeys = Object.keys(subjectLookup(d)).filter(k => DEFAULT_SUBJECT_KEYS.includes(k) || used.has(k));
  }
  return d;
}
""")
s, n = re.subn(r"const SUBJECT_SHORT = \{[^}]*\};", "const SUBJECT_SHORT = { trk:'Türkçe', mat:'Mat', hay:'Hayat', sci:'Fen', sbl:'Sosyal', ink:'İnkılap', ing:'İngilizce',\n"
               "  alm:'Almanca', fra:'Fransızca', ita:'İtalyanca', rel:'Din', art:'Sanat', mus:'Müzik', gym:'Beden', tec:'Tekno', bil:'Bilişim',\n"
               "  edb:'Edebiyat', sto:'Tarih', geo:'Coğrafya', fiz:'Fizik', kim:'Kimya', biy:'Biyoloji', fel:'Felsefe', oku:'Okuma' };", s)
assert n == 1
rep("const label = sub ? SUBJECT_SHORT[sub] : it.title;", "const label = sub ? (SUBJECT_SHORT[sub] || SUBJECTS[sub].name) : it.title;")
# Seçili çocuğun dersleri: her çizimde güncel; form varsayılanları o çocuğun derslerinden
rep("function renderAll(){\n  renderHeader(); renderNav();", "function renderAll(){\n  syncSubjects();\n  renderHeader(); renderNav();")
rep("function renderGorev(){\n", "function renderGorev(){\n  { const ks = Object.keys(SUBJECTS); if (!ks.includes(tfSub)) tfSub = ks[0]; if (gfSub !== 'all' && !ks.includes(gfSub)) gfSub = 'all'; }\n")
rep("function renderPlanla(){\n", "function renderPlanla(){\n  { const ks = Object.keys(SUBJECTS); if (!ks.includes(efSub)) efSub = ks[0]; }\n")
rep("function renderDersler(){\n", "function renderDersler(){\n  if (derSubject !== 'all' && !Object.keys(SUBJECTS).includes(derSubject)) derSubject = 'all';\n")
for v in ("t", "e"):
    rep(f"const subOpts = (SUBJECTS[{v}.subject] ? '' : '<option value=\"' + esc({v}.subject || '') + '\" selected>' + esc({v}.subject || '— Ders yok —') + '</option>') +",
        f"const subOpts = (Object.keys(SUBJECTS).includes({v}.subject) ? '' : '<option value=\"' + esc({v}.subject || '') + '\" selected>' + esc((SUBJECTS[{v}.subject] || {{}}).name || {v}.subject || '— Ders yok —') + '</option>') +")
# Toplu eklemede Türk okulu dersleri de tanınsın (önce gelenler önce eşleşir)
rep("const BULK_SUBJECTS = {\n", "const BULK_SUBJECTS = {\n  ink: ['inkılap tarihi','inkılap','inkilap'],\n  trk: ['türkçe','turkce'],\n  edb: ['türk dili ve edebiyatı','edebiyat'],\n"
    "  sbl: ['sosyal bilgiler','sosyal'],\n  hay: ['hayat bilgisi','hayat'],\n  bil: ['bilişim teknolojileri','bilişim','bilisim'],\n"
    "  alm: ['almanca','deutsch'],\n  fiz: ['fizik'],\n  kim: ['kimya'],\n  biy: ['biyoloji'],\n  fel: ['felsefe'],\n  oku: ['kitap okuma','okuma'],\n")

# ---------------------------------------------------------------- Kelime Avı yok ---
# Bu aile için İtalyanca günlük kelime oyunu istenmedi (04 Ara): bölüm ve ana ekran kartı kaldırılır.
cut("/* ---- Günlük Kelime Avı: her gün 10 İtalyanca kelime", "/* ---- Argo'dan gelen ödevler ve promemoria")
rep("    /* Günlük Kelime Avı */\n    vocabCard() +\n", "")
cut("    (() => { const v = vocabToday();", "  '</div>';\n}\n/* ---- Devam eden ödevler: tek sayfalık A4 PDF ---- */")  # Panel XP kartındaki kelime satırı

# Sınıf boşsa ana ekrandaki küçük sınıf etiketi gizlenir.
rep("""'<span class="text-[12px] font-semibold text-on-surface-variant"><span class="px-1.5 py-0.5 rounded bg-surface-container-high text-tertiary-fixed text-[12px] font-extrabold uppercase mr-1">' + esc(state.student.grade) + '</span> ' + activeCount""",
    """'<span class="text-[12px] font-semibold text-on-surface-variant">' + (state.student.grade ? '<span class="px-1.5 py-0.5 rounded bg-surface-container-high text-tertiary-fixed text-[12px] font-extrabold uppercase mr-1">' + esc(state.student.grade) + '</span> ' : '') + activeCount""")
# Program başlığı: İtalyanca başlık ve ana uygulamanın okul saatleri yok
rep("""Orario Settimanale — Haftalık Program</p><p class="text-[12px] font-semibold text-on-surface-variant">' + esc(state.student.name) + ' • ' + esc(state.student.grade) + ' • Okul: 08:00-13:50</p>""",
    """Haftalık Program</p><p class="text-[12px] font-semibold text-on-surface-variant">' + esc(state.student.name) + (state.student.grade ? ' • ' + esc(state.student.grade) : '') + '</p>""")

# ---------------------------------------------------------------- seviye unvanları ---
# Kızlara uygun unvanlar (ana uygulamadaki "Kod Şövalyesi", "Boss Termonatör" vb. yerine).
s, n = re.subn(r"const LEVEL_TITLES = \[[^\]]*\];",
               "const LEVEL_TITLES = ['Minik Yıldız','Meraklı Kelebek','Parlak Kalem','Işıltılı Kâşif','Bilgi Perisi',"
               "'Gökkuşağı Ustası','Elmas Zihin','Bilgi Prensesi','Zekâ Kraliçesi','Efsane Yıldız'];", s)
assert n == 1

# ---------------------------------------------------------------- Argo yok ---
cut("/* ---- Argo'dan gelen ödevler ve promemoria", "function statsCard(){")
rep("    /* Argo'dan otomatik gelen ödevler */\n    argoInboxCard() +\n", "    /* Aile özeti: tüm çocuklar */\n    familySummaryCard() +\n")

# ---------------------------------------------------------------- başlık / rol ---
rep("  $('#role-student img').src = AVATAR_RUZ;\n  $('#role-parent img').src = AVATAR_SERKAN;",
    "  $('#role-student img').src = childAvatar();\n  $('#role-student-name').textContent = childName(activeChild());\n  $('#role-parent img').src = PARENT_AVATAR;\n  $('#role-parent-name').textContent = family.parentName;")
cut("function switchRole(role){", "function showView(v){", r"""function switchRole(role){
  if (role === 'parent') {
    if (ui.role === 'parent') return;
    askPin(() => { ui.role = 'parent'; ui.view = 'panel'; saveUI(); markEntered(); renderAll(); toast('🛡️ Hoş geldin ' + family.parentName + '! Komutan Paneli açıldı'); });
  } else {
    openProfilePicker();
  }
}
/* ---------- Giriş: "Kim giriyor?" (her açılışta bir kez) ---------- */
const SS_ENTER = 'odevAvciAileGiris';
function markEntered(){ try { sessionStorage.setItem(SS_ENTER, '1'); } catch(e) {} }
function hasEntered(){ try { return sessionStorage.getItem(SS_ENTER) === '1'; } catch(e) { return true; } }
function childQuickStats(c){
  return withChild(c, () => ({
    lv: levelOf(state.totalXp).level,
    xp: state.totalXp || 0, gold: state.gold || 0,
    active: state.tasks.filter(t => t.status === 'active').length,
    today: state.tasks.filter(t => t.status === 'active' && (t.dueDate === todayStr() || isOverdue(t))).length,
    pending: state.tasks.filter(t => t.status === 'pending').length + state.redemptions.filter(r => r.status === 'pending').length,
    missed: state.tasks.filter(t => t.status === 'missed').length
  }));
}
function openProfilePicker(){
  const n = family.children.length;
  const cols = n === 1 ? 'grid-cols-1' : (n === 2 || n === 4) ? 'grid-cols-2' : 'grid-cols-3';
  const cards = family.children.map(c => {
    const st = childQuickStats(c), cur = c.id === family.activeId;
    return '<button onclick="enterChild(\'' + c.id + '\')" class="flex flex-col items-center gap-1.5 p-3 rounded-xl bg-surface-container-lowest min-w-0 ' + (cur ? 'ring-2 ring-primary-container' : 'ring-1 ring-surface-container-highest') + ' active:scale-95 transition-transform">' +
      '<img src="' + childAvatar(c) + '" class="w-14 h-14 rounded-full" alt="">' +
      '<span class="text-[14px] font-extrabold text-on-surface truncate max-w-full">' + esc(childName(c)) + '</span>' +
      '<span class="text-[10px] font-extrabold text-on-surface-variant">LVL ' + st.lv + (st.today ? ' • ' + st.today + ' görev' : '') + '</span>' +
    '</button>';
  }).join('');
  openDetail('<div class="flex flex-col gap-4">' +
    '<div class="text-center"><h3 class="text-[20px] font-extrabold text-primary">Kim giriyor? 👋</h3>' +
    '<p class="text-[12px] font-semibold text-on-surface-variant mt-1">Profilini seç</p></div>' +
    '<div class="grid ' + cols + ' gap-2">' + cards + '</div>' +
    '<button onclick="closeDetail();switchRole(\'parent\')" class="btn-orange"><img src="' + PARENT_AVATAR + '" class="w-6 h-6 rounded-full" alt="">' + esc(family.parentName) + ' · Veli Girişi (PIN)</button>' +
  '</div>');
}
function enterChild(id){
  if (!setActiveChild(id)) return;
  ui.role = 'student'; ui.view = 'home'; saveUI(); markEntered();
  closeDetail(); renderAll(); window.scrollTo({ top: 0 });
  toast('👋 Hoş geldin ' + childName(activeChild()) + '!');
}
/* Veli ekranlarının üstünde: hangi çocuk için çalışıldığını seçen çubuk. */
function parentPickChild(id){ if (id !== family.activeId && setActiveChild(id)) { renderAll(); toast(childName(activeChild()) + ' seçildi'); } }
function childBar(){
  return '<div class="px-gutter mb-3"><div class="flex flex-wrap gap-1.5 p-1 bg-surface-container-lowest rounded-2xl shadow-[inset_0_2px_5px_rgba(0,0,0,0.6)]">' +
    family.children.map(c => {
      const on = c.id === family.activeId, st = childQuickStats(c);
      return '<button onclick="parentPickChild(\'' + c.id + '\')" class="flex items-center gap-1.5 px-2.5 py-1.5 rounded-xl text-[12px] font-extrabold whitespace-nowrap transition-all ' +
        (on ? 'bg-primary-container text-on-primary-container shadow-[0_3px_0_#070a11]' : 'text-on-surface-variant') + '">' +
        '<img src="' + childAvatar(c) + '" class="w-6 h-6 rounded-full" alt="">' + esc(childName(c)) +
        (st.pending ? '<span class="min-w-[18px] h-[18px] px-1 rounded-full bg-secondary-container text-on-secondary text-[10px] leading-[18px] text-center">' + st.pending + '</span>' : '') +
      '</button>';
    }).join('') +
  '</div></div>';
}
/* Veli Paneli: tüm çocukların özeti. */
function familySummaryCard(){
  if (family.children.length < 2) return '';
  return '<div class="rounded-lg bg-surface-container p-space-md flex flex-col gap-2 shadow-md">' +
    '<span class="text-[18px] font-bold text-on-surface flex items-center gap-2"><span class="material-symbols-outlined text-tertiary-fixed-dim">family_restroom</span>Aile Özeti</span>' +
    family.children.map(c => {
      const st = childQuickStats(c), on = c.id === family.activeId;
      return '<button onclick="parentPickChild(\'' + c.id + '\')" class="w-full text-left flex items-center gap-2.5 p-2.5 rounded-lg ' + (on ? 'bg-primary-container/10 ring-1 ring-primary-container/50' : 'bg-surface-container-lowest') + '">' +
        '<img src="' + childAvatar(c) + '" class="w-10 h-10 rounded-full shrink-0" alt="">' +
        '<span class="flex-1 min-w-0"><span class="block text-[14px] font-extrabold text-on-surface truncate">' + esc(childName(c)) + ' <span class="text-[11px] text-primary-container">LVL ' + st.lv + '</span></span>' +
        '<span class="block text-[11px] font-semibold text-on-surface-variant">' + nf(st.xp) + ' XP • ' + nf(st.gold) + ' 🪙 • ' + st.active + ' aktif görev' +
          (st.missed ? ' • <span class="text-error">' + st.missed + ' yapılmadı</span>' : '') + '</span></span>' +
        (st.pending ? '<span class="px-2 py-0.5 rounded-full bg-secondary-container/20 text-secondary text-[11px] font-extrabold shrink-0">' + st.pending + ' onay</span>' : '') +
      '</button>';
    }).join('') +
  '</div>';
}
/* Ayarlar: çocukları yönet (ad, görünen ad, sınıf, avatar; ekle/sil). */
function childrenSettingsHtml(){
  const emojiOpts = cur => AVATAR_EMOJIS.map(e => '<option value="' + e + '"' + (e === cur ? ' selected' : '') + '>' + e + '</option>').join('');
  return '<section class="card flex flex-col gap-3">' +
    '<h3 class="text-[16px] font-extrabold text-primary flex items-center gap-2"><span class="material-symbols-outlined text-primary-container">family_restroom</span>Aile Üyeleri</h3>' +
    '<p class="text-[12px] font-semibold text-on-surface-variant">İsimleri düzenle, çocuk ekle ya da çıkar. Her çocuğun görevleri, sınavları, XP\'si, altını ve ödülleri ayrıdır.</p>' +
    '<div class="rounded-lg bg-surface-container-lowest p-3 flex items-center gap-2.5">' +
      '<img src="' + PARENT_AVATAR + '" class="w-10 h-10 rounded-full shrink-0" alt="">' +
      '<div class="flex-1"><label class="lbl">Veli adı</label><input id="ch-parent" class="inp" maxlength="20" value="' + esc(family.parentName) + '"></div>' +
    '</div>' +
    family.children.map(c =>
      '<div class="rounded-lg bg-surface-container-lowest p-3 flex flex-col gap-2' + (c.id === family.activeId ? ' ring-1 ring-primary-container/40' : '') + '">' +
        '<div class="flex items-center gap-2">' +
          '<img id="ch-img-' + c.id + '" src="' + childAvatar(c) + '" class="w-10 h-10 rounded-full shrink-0" alt="">' +
          '<select id="ch-av-' + c.id + '" onchange="previewChildAvatar(\'' + c.id + '\')" class="inp !w-20 !py-1.5 text-center !text-[18px]" aria-label="Avatar">' + emojiOpts(c.avatar) + '</select>' +
          '<span class="flex-1"></span>' +
          (family.children.length > 1 ? '<button onclick="deleteChild(\'' + c.id + '\')" class="p-2 rounded-full bg-error-container/15 text-error" aria-label="Çocuğu sil"><span class="material-symbols-outlined text-base">delete</span></button>' : '') +
        '</div>' +
        '<div class="grid grid-cols-2 gap-2">' +
          '<div><label class="lbl">Ad *</label><input id="ch-name-' + c.id + '" class="inp" maxlength="30" value="' + esc(c.data.student.name || '') + '"></div>' +
          '<div><label class="lbl">Görünen ad</label><input id="ch-nick-' + c.id + '" class="inp" maxlength="20" placeholder="Takma ad" value="' + esc(c.data.student.nickname || '') + '"></div>' +
        '</div>' +
        '<div><label class="lbl">Sınıf</label><input id="ch-grade-' + c.id + '" class="inp" maxlength="30" placeholder="ör. 7. Sınıf" value="' + esc(c.data.student.grade || '') + '"></div>' +
        '<button onclick="editChildSubjects(\'' + c.id + '\')" class="w-full py-2 rounded-full bg-surface-container-high text-[12px] font-extrabold text-on-surface flex items-center justify-center gap-1.5"><span class="material-symbols-outlined text-base text-primary-container">menu_book</span>Dersler (' + ((c.data.subjectKeys || []).length) + ')</button>' +
      '</div>').join('') +
    '<button onclick="saveChildren()" class="btn-green"><span class="material-symbols-outlined">save</span>Bilgileri Kaydet</button>' +
    (family.children.length < MAX_CHILDREN ? '<button onclick="addChild()" class="btn-ghost"><span class="material-symbols-outlined">person_add</span>Çocuk Ekle</button>' : '') +
  '</section>';
}
function previewChildAvatar(id){
  const c = childById(id), sel = $('#ch-av-' + id), img = $('#ch-img-' + id);
  if (c && sel && img) img.src = emojiAvatar(sel.value, c.color);
}
/* Formdaki değerleri uygular; ad boşsa false döner. */
function applyChildrenForm(){
  const val = (k, c) => { const el = $('#ch-' + k + '-' + c.id); return el ? String(el.value).trim() : null; };
  if (family.children.some(c => val('name', c) === '')) { toast('⚠️ Her çocuğun bir adı olmalı'); return false; }
  const pe = $('#ch-parent'); if (pe && String(pe.value).trim()) family.parentName = String(pe.value).trim();
  family.children.forEach(c => {
    const name = val('name', c); if (name === null) return;
    c.data.student.name = name;
    c.data.student.nickname = val('nick', c) || name;
    c.data.student.grade = val('grade', c) || '';
    const av = val('av', c); if (av) c.avatar = av;
  });
  return true;
}
function saveChildren(){
  if (ui.role !== 'parent' || !applyChildrenForm()) return;
  save(); renderAll(); toast('✅ Aile bilgileri kaydedildi');
}
function addChild(){
  if (ui.role !== 'parent' || family.children.length >= MAX_CHILDREN) return;
  if (!applyChildrenForm()) return;
  const used = new Set(family.children.map(x => x.data.student.name));
  const c = newChild(family.children.length + 1, DEFAULT_CHILD_NAMES.find(x => !used.has(x)) || ('Çocuk ' + (family.children.length + 1)));
  c.avatar = AVATAR_EMOJIS.find(e => !family.children.some(x => x.avatar === e)) || c.avatar;
  c.data.settings = family.settings;
  family.children.push(c);
  save(); renderAll(); toast('➕ ' + childName(c) + ' eklendi — adını buradan düzenle');
}
function deleteChild(id){
  if (ui.role !== 'parent' || family.children.length <= 1) return;
  const c = childById(id); if (!c) return;
  askConfirm('Çocuğu sil', childName(c) + ' ve tüm verileri (görevler, sınavlar, XP, altın, ödüller) kalıcı olarak silinecek. Emin misin?', () => {
    family.children = family.children.filter(x => x.id !== id);
    if (family.activeId === id) { family.activeId = family.children[0].id; state = family.children[0].data; }
    save(); renderAll(); toast('Çocuk silindi');
  }, 'Sil');
}
/* Ayarlar: seçili çocuğun dersleri (sınıf hazırları, tek tek seçim, kendi dersini ekleme). */
const CUSTOM_SUBJECT_ICONS = ['school','smart_toy','theater_comedy','piano','draw','sports_gymnastics','pool','sports_tennis','emoji_objects','star','calculate','science','language','music_note','palette','computer'];
let sjIcon = 'school';
function subjectUsage(d){
  const u = {};
  (d.tasks || []).concat(d.exams || []).forEach(x => { if (x.subject) u[x.subject] = (u[x.subject] || 0) + 1; });
  return u;
}
function orderedSubjectKeys(d, keys){ const set = new Set(keys); return Object.keys(subjectLookup(d)).filter(k => set.has(k)); }
function subjectsSettingsHtml(){
  const c = activeChild(), d = c.data, lookup = subjectLookup(d), on = new Set(d.subjectKeys || []), used = subjectUsage(d);
  const keys = Object.keys(SUBJECT_CATALOG).concat(Object.keys(d.customSubjects || {}));
  return '<section id="subj-section" class="card flex flex-col gap-3">' +
    '<h3 class="text-[16px] font-extrabold text-primary flex items-center gap-2"><img src="' + childAvatar(c) + '" class="w-7 h-7 rounded-full" alt="">' + esc(kimin(childName(c))) + ' Dersleri</h3>' +
    '<p class="text-[12px] font-semibold text-on-surface-variant">Görev, sınav ve programda yalnızca işaretli dersler çıkar. Başka bir çocuğun derslerini düzenlemek için üstten onu seç. Sınıfa göre hızlı seçim:</p>' +
    '<div class="flex flex-wrap gap-1.5">' + SUBJECT_PRESETS.map(p => '<button onclick="applySubjectPreset(\'' + p.id + '\')" class="px-3 py-1.5 rounded-full bg-surface-container-high text-on-surface text-[12px] font-extrabold">' + p.label + '</button>').join('') + '</div>' +
    '<div class="grid grid-cols-2 gap-1.5">' + keys.map(k => {
      const sj = lookup[k], custom = !SUBJECT_CATALOG[k];
      return '<label class="flex items-center gap-2 p-2 rounded-lg cursor-pointer ' + (on.has(k) ? 'bg-primary-container/10 ring-1 ring-primary-container/40' : 'bg-surface-container-lowest') + '">' +
        '<input type="checkbox" class="accent-fuchsia-400 w-4 h-4 shrink-0"' + (on.has(k) ? ' checked' : '') + ' onchange="toggleSubject(\'' + k + '\', this.checked)">' +
        '<span class="material-symbols-outlined text-base shrink-0 ' + (on.has(k) ? 'text-primary-container' : 'text-on-surface-variant') + '">' + sj.icon + '</span>' +
        '<span class="text-[12px] font-bold text-on-surface leading-tight min-w-0 flex-1">' + esc(sj.name) + (used[k] ? ' <span class="text-[10px] font-semibold text-on-surface-variant">(' + used[k] + ')</span>' : '') + '</span>' +
        (custom && !used[k] ? '<button onclick="event.preventDefault();deleteCustomSubject(\'' + k + '\')" class="text-error shrink-0 leading-none" aria-label="Dersi sil"><span class="material-symbols-outlined text-base">close</span></button>' : '') +
      '</label>';
    }).join('') + '</div>' +
    '<div class="rounded-lg bg-surface-container-lowest p-3 flex flex-col gap-2">' +
      '<label class="lbl">Listede olmayan bir ders ekle</label>' +
      '<div class="flex flex-wrap gap-1" id="sj-icons">' + CUSTOM_SUBJECT_ICONS.map(i => '<button onclick="pickSubjectIcon(this, \'' + i + '\')" class="w-8 h-8 rounded-lg flex items-center justify-center ' + (i === sjIcon ? 'bg-primary-container text-on-primary-container' : 'bg-surface-container-high text-on-surface-variant') + '"><span class="material-symbols-outlined text-base">' + i + '</span></button>').join('') + '</div>' +
      '<div class="flex gap-2"><input id="sj-name" class="inp flex-1" maxlength="30" placeholder="ör. Robotik, Satranç, Piyano">' +
      '<button onclick="addCustomSubject()" class="px-4 rounded-full bg-primary-container text-on-primary-container text-[13px] font-extrabold shrink-0">Ekle</button></div>' +
    '</div>' +
  '</section>';
}
function rerenderKeepScroll(){ const y = window.scrollY; renderAll(); window.scrollTo(0, y); }
function pickSubjectIcon(btn, icon){
  sjIcon = icon;
  $$('#sj-icons button').forEach(b => { const on = b === btn; b.classList.toggle('bg-primary-container', on); b.classList.toggle('text-on-primary-container', on); b.classList.toggle('bg-surface-container-high', !on); b.classList.toggle('text-on-surface-variant', !on); });
}
function toggleSubject(key, on){
  if (ui.role !== 'parent') return;
  const set = new Set(state.subjectKeys || []);
  if (on) set.add(key);
  else { if (set.size <= 1) { toast('⚠️ En az bir ders seçili kalmalı'); rerenderKeepScroll(); return; } set.delete(key); }
  state.subjectKeys = orderedSubjectKeys(state, [...set]);
  save(); rerenderKeepScroll();
}
function applySubjectPreset(id){
  if (ui.role !== 'parent') return;
  const p = SUBJECT_PRESETS.find(x => x.id === id); if (!p) return;
  const keepCustom = Object.keys(state.customSubjects || {}).filter(k => (state.subjectKeys || []).includes(k));
  state.subjectKeys = orderedSubjectKeys(state, p.keys.concat(keepCustom));
  save(); rerenderKeepScroll(); toast('📚 ' + childName(activeChild()) + ': ' + p.label + ' dersleri seçildi');
}
function addCustomSubject(){
  if (ui.role !== 'parent') return;
  const name = (($('#sj-name') || {}).value || '').trim();
  if (!name) { toast('⚠️ Ders adını yaz'); return; }
  const low = name.toLocaleLowerCase('tr-TR');
  const same = Object.entries(subjectLookup(state)).find(([k, v]) => v.name.toLocaleLowerCase('tr-TR') === low);
  if (same) {
    state.subjectKeys = orderedSubjectKeys(state, (state.subjectKeys || []).concat(same[0]));
    save(); rerenderKeepScroll(); toast('Bu ders zaten listede — işaretlendi'); return;
  }
  const key = 'c' + uid();
  state.customSubjects[key] = { name, icon: sjIcon || 'school', it: name };
  state.subjectKeys = orderedSubjectKeys(state, (state.subjectKeys || []).concat(key));
  save(); rerenderKeepScroll(); toast('📚 ' + name + ' eklendi');
}
function deleteCustomSubject(key){
  if (ui.role !== 'parent' || !state.customSubjects[key]) return;
  if (subjectUsage(state)[key]) { toast('Bu derste görev/sınav var; silmek yerine işaretini kaldır'); return; }
  if ((state.subjectKeys || []).length <= 1 && state.subjectKeys.includes(key)) { toast('⚠️ En az bir ders seçili kalmalı'); return; }
  const name = state.customSubjects[key].name;
  delete state.customSubjects[key];
  state.subjectKeys = (state.subjectKeys || []).filter(k => k !== key);
  save(); rerenderKeepScroll(); toast(name + ' silindi');
}
function editChildSubjects(id){
  if (ui.role !== 'parent') return;
  if (!applyChildrenForm()) return;
  setActiveChild(id); renderAll();
  const el = $('#subj-section');
  if (el) window.scrollTo({ top: el.getBoundingClientRect().top + window.scrollY - 90, behavior: 'smooth' });
}
/* Her çocuk için süresi geçen görev ve sınav alarmı kontrolü (seçili olmayanlar sessiz). */
function familyChecks(){
  const act = activeChild();
  family.children.forEach(c => withChild(c, () => { checkAlarms(); autoMissCheck(c !== act); }));
}
""")

# autoMissCheck: bulut satırları yok, sessiz mod, çocuk adı
rep("function autoMissCheck(){\n  if (!state || !state.tasks) return;\n"
    "  if (state.settings && state.settings.firebase && !FB.ready) return; // önce buluttaki güncel veriyi bekle\n"
    "  if (FB.connected && FB.ready && FB.base && !FB.base.autoMissFrom) fbPush(); // başlangıç zamanını buluta yaz\n",
    "function autoMissCheck(quiet){\n  if (!state || !state.tasks) return;\n")
rep("  if (!missed.length) return;\n  recalcStreak(); save(); renderAll();\n  const total = missed.reduce((a, t) => a + (t.penaltyXp || 0), 0);\n  toast('⏰ Süresi geçen '",
    "  if (!missed.length) return;\n  recalcStreak(); save(); if (!quiet) renderAll();\n  const total = missed.reduce((a, t) => a + (t.penaltyXp || 0), 0);\n"
    "  toast((family.children.length > 1 ? (state.student.nickname || state.student.name) + ': ' : '') + '⏰ Süresi geçen '")
rep("      toast('🚨 BOSS ALARMI: ' + e.title",
    "      toast('🚨 BOSS ALARMI: ' + (family.children.length > 1 ? (state.student.nickname || state.student.name) + ' • ' : '') + e.title")
rep("setInterval(() => { checkAlarms(); autoMissCheck(); }, 60000);", "setInterval(familyChecks, 60000);")

# ---------------------------------------------------------------- ayarlar ---
pin_notify = segment("    /* PIN */", "    /* Firebase */")
yedek = segment("    /* Yedek */", "    '<p class=\"text-center text-[11px] font-semibold text-outline-variant\">Ödev Avcısı v1.0")
yedek = yedek.replace(">Ruz İlerlemesini Sıfırla</button>", ">' + esc(kimin(state.student.nickname || state.student.name)) + ' İlerlemesini Sıfırla</button>")
yedek = yedek.replace(">Tüm Verileri Sıfırla</button>", ">Tüm Verileri Sil (bütün aile)</button>")
yedek = yedek.replace(">Dışa Aktar</button>", ">Dışa Aktar (aile)</button>")
assert "İlerlemesini Sıfırla" in yedek and "bütün aile" in yedek
pin_notify = pin_notify.replace("Cihazda ve bulutta düz metin değil", "Tüm çocuklar için ortaktır; cihazda düz metin değil")
cut("function renderAyarlar(){", "function savePin(){", "function renderAyarlar(){\n"
    "  $('#main').innerHTML = '<div class=\"flex flex-col w-full px-gutter gap-space-lg pb-6\">' +\n"
    "    '<h2 class=\"text-[22px] font-extrabold text-primary flex items-center gap-2\"><span class=\"material-symbols-outlined text-primary-container\">settings</span>Ayarlar</h2>' +\n"
    "    /* Çocuklar */\n    childrenSettingsHtml() +\n    /* Seçili çocuğun dersleri */\n    subjectsSettingsHtml() +\n"
    + pin_notify + yedek +
    "    '<p class=\"text-center text-[11px] font-semibold text-outline-variant\">Ödev Avcısı · Aile • veriler yalnızca bu cihazda saklanır 💚</p>' +\n"
    "  '</div>';\n}\n")
cut("function fbConnectForm(){", "function exportData(){")

# ---------------------------------------------------------------- yedek / sıfırlama ---
cut("function exportData(){", "function resetProgress(){", r"""function exportData(){
  const blob = new Blob([familyJSON(family, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'odev-avcisi-aile-yedek-' + todayStr() + '.json';
  a.click(); URL.revokeObjectURL(a.href);
  toast('💾 Aile yedeği indirildi');
}
/* Aile yedeği (tüm çocuklar) ya da tek çocuklu Ödev Avcısı yedeği (seçili çocuğa) yüklenir. */
function importData(input){
  const f = input.files && input.files[0]; if (!f) return;
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const s = JSON.parse(reader.result);
      if (s && Array.isArray(s.children)) {
        askConfirm('Aile yedeğini yükle', 'Tüm aile verileri yedekteki ' + s.children.length + ' çocuğun verileriyle değiştirilecek. Devam?', () => {
          family = normalizeFamily(s); state = activeChild().data; save(); renderAll(); toast('✅ Aile yedeği yüklendi');
        }, 'Yükle');
      } else if (s && s.version && Array.isArray(s.tasks)) {
        const c = activeChild();
        askConfirm('Yedeği yükle', childName(c) + ' profilinin verileri bu yedektekilerle değiştirilecek. Diğer çocuklar etkilenmez. Devam?', () => {
          c.data = ensureSubjects(migrate(s)); c.data.settings = family.settings; state = c.data;
          save(); renderAll(); toast('✅ Yedek ' + childName(c) + ' profiline yüklendi');
        }, 'Yükle');
      } else throw new Error('Geçersiz dosya');
    } catch(e) { toast('⚠️ Dosya okunamadı!'); }
  };
  reader.readAsText(f);
}
function resetData(){
  askConfirm('TÜM VERİLERİ SİL', 'Bütün çocuk profilleri, görevler, XP, sınavlar, ödüller ve PIN silinir; uygulama ilk açılış hâline (' + DEFAULT_CHILD_NAMES.join(', ') + ' boş profilleri) döner. Bu işlem geri alınamaz!', () => {
    family = normalizeFamily(seedFamily()); state = activeChild().data; save(); renderAll(); toast('Uygulama sıfırlandı');
  }, 'Sıfırla');
}
""")
rep("askConfirm('RUZ İLERLEMESİNİ SIFIRLA', ",
    "askConfirm(kimin(state.student.nickname || state.student.name).toLocaleUpperCase('tr-TR') + ' İLERLEMESİNİ SIFIRLA', ")
rep("toast('Ruz ilerlemesi sıfırlandı: LVL 1 • 0 XP');",
    "toast(kimin(state.student.nickname || state.student.name) + ' ilerlemesi sıfırlandı: LVL 1 • 0 XP');")

# ---------------------------------------------------------------- program ---
rep(">Okul Programını Orijinal Haline Sıfırla</button>", ">Okul Derslerini Programdan Temizle</button>")
rep("askConfirm('Okul programını geri yükle', 'Okul ders programı orijinal haline sıfırlanır (kurs/etüt girdilerin silinmez).',",
    "askConfirm('Okul derslerini temizle', 'Programdaki okul dersleri silinir (kurs/etüt girdilerin kalır).',")
rep("save(); renderPlanla(); toast('📅 Okul programı geri yüklendi (30 ders)');\n  }, 'Geri Yükle');",
    "save(); renderPlanla(); toast('📅 Okul dersleri temizlendi');\n  }, 'Temizle');")

# ---------------------------------------------------------------- metinler ---
rep("Rüzgar, seçtiğiniz büyük ödülü", "' + esc(state.student.nickname || state.student.name) + ', seçtiğiniz büyük ödülü")
rep("const mf = { name: 'Ödev Avcısı', short_name: 'Ödev Avcısı',", "const mf = { name: 'Ödev Avcısı · Aile', short_name: 'Ödev Avcısı',")
# İsimden sonra gelen ekler: Türkçe ses uyumuna göre (kimin / kime)
s = re.sub(r"esc\(state\.student\.nickname(?: \|\| '')?\) \+ '(?:\\'un|\"nin|\\'nin)", "esc(kimin(state.student.nickname)) + '", s)
s = re.sub(r"\(state\.student\.nickname \|\| ''\) \+ '\\'un", "kimin(state.student.nickname) + '", s)
s = re.sub(r"state\.student\.nickname \+ '\"nin", "kimin(state.student.nickname) + '", s)
s = re.sub(r"esc\(state\.student\.nickname\) \+ '\\'a ", "esc(kime(state.student.nickname)) + ' ", s)
left = re.findall(r"nickname[^+;]{0,12}\+ '(?:\\'|\")(?:un|nin|ın|in|a|e)\b", s)
assert not left, left

# ---------------------------------------------------------------- başlat ---
cut("/* ---------- Başlat ---------- */", "</script>", r"""/* Veli ekranlarının hepsinin üstüne çocuk seçici çubuğu eklenir. */
['renderPanel', 'renderGorev', 'renderCalendar', 'renderPlanla', 'renderOdulmgr', 'renderAyarlar'].forEach(name => {
  const orig = window[name];
  window[name] = function(){
    const r = orig.apply(this, arguments);
    if (ui.role === 'parent') $('#main').insertAdjacentHTML('afterbegin', childBar());
    return r;
  };
});

/* ---------- Başlat ---------- */
/* Yeni açılışta veli modu kapanır (PIN tekrar istenir) ve "Kim giriyor?" ekranı gelir. */
if (!hasEntered() && ui.role === 'parent') { ui.role = 'student'; ui.view = 'home'; saveUI(); }
checkBadges();
renderAll();
familyChecks();
if (!hasEntered()) openProfilePicker();
""")

# ---------------------------------------------------------------- renk paleti ---
# Aile sürümü 3 kız için daha feminen: koyu tema korunur; lacivert -> mürdüm/erik,
# neon yeşil (primary) -> pembe, turuncu (secondary) -> lila, gök mavisi (tertiary) -> şeftali.
PALETTE = {
    # zeminler ve metin
    "#0f131d": "#1a1120", "#0a0e18": "#130b18", "#070a11": "#0c0610", "#171b26": "#22162a",
    "#1c1f2a": "#281a31", "#262a35": "#33233d", "#313540": "#3e2c49", "#353944": "#43304f",
    "#2c303b": "#352840", "#dfe2f1": "#f6e9f2", "#b9cbb9": "#d9c2d3", "#849585": "#a48a9f",
    "#3b4b3d": "#54404f",
    # primary: neon yeşil -> pembe
    "#00ff88": "#ff7eb6", "#00e479": "#ff5ca3", "#60ff99": "#ffa6cd", "#f1ffef": "#fff0f7",
    "#007139": "#7a1f4c", "#003919": "#4a0d2c", "#006d37": "#b02e6c", "#005228": "#8a2257",
    "#00210c": "#3a0820",
    # secondary: turuncu -> lila
    "#fe6b00": "#b77cff", "#ffb693": "#dcbcff", "#ffdbcc": "#efdcff", "#561f00": "#2f0d55",
    "#572000": "#4b1d80", "#7a3000": "#5d2a99", "#351000": "#22083f",
    # tertiary: gök mavisi -> şeftali
    "#7bd0ff": "#ffb38f", "#c4e7ff": "#ffd8c6", "#bae4ff": "#ffd3bd", "#f8fbff": "#fff7f2",
    "#001e2c": "#3a1406", "#00354a": "#4d1d0b", "#004c69": "#6b2c12", "#00698f": "#8a3c1a",
    # PDF (beyaz kâğıt) vurguları
    "#00a85a": "#e0569a", "#1f5f3a": "#8a2257", "#14532d": "#7a1f4c", "#eef7f1": "#fdeef5",
    "#c25100": "#7b3fc4", "#f0a35e": "#c9a7ff", "#fff6ee": "#f8f1ff",
}
s = re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: PALETTE.get(m.group(0).lower(), m.group(0)), s)
for a, b in {"rgba(0,255,136": "rgba(255,126,182", "rgba(254,107,0": "rgba(183,124,255",
             "rgba(255,107,0": "rgba(183,124,255", "rgba(255,68,0": "rgba(150,80,240"}.items():
    s = s.replace(a, b)
rep("accent-orange-500", "accent-fuchsia-400", 2)
# Ders renkleri: pastel ve birbirinden ayırt edilebilir
s, n = re.subn(r"const SUBJECT_COLORS = \{[^}]*\};",
               "const SUBJECT_COLORS = { mat:'#ff7eb6', ita:'#ffb38f', sci:'#b77cff', sto:'#f4a3a3', geo:'#7fd8c4', ing:'#8fb8ff',\n"
               "  fra:'#c9a7ff', art:'#ff9ee8', mus:'#ffd36e', tec:'#a5d98a', rel:'#d4b8a8', gym:'#ffa26b', trk:'#ff8fa3', hay:'#9be3a9',\n"
               "  sbl:'#f7c59f', ink:'#ff6b6b', alm:'#c0a4ff', edb:'#e8a0bf', fiz:'#8fd3ff', kim:'#b5e48c', biy:'#99e2b4', fel:'#d0b3ff',\n"
               "  oku:'#ffd6a5', bil:'#7ad7f0' };", s)
assert n == 1
for old in ("#00ff88", "#fe6b00", "#7bd0ff", "#0f131d", "rgba(0,255,136", "rgba(254,107,0", "accent-orange"):
    assert old not in s, old + " kaldı"

# ---------------------------------------------------------------- son kontroller ---
for bad in ("VOCAB", "vocabCard", "Kelime Avı", "Boss Termonatör", "Kod Şövalyesi", "AVATAR_SERKAN", "AVATAR_RUZ", "firebase", "Firebase", "argoInbox", "argoSync", "Rüzgar", "Ruz", "Serkan", "Terza", "fbPush", "fbConnect", "gstatic"):
    hits = [m.start() for m in re.finditer(re.escape(bad), s)]
    assert not hits, f"{bad} kaldı: " + " | ".join(s[h - 40:h + 40].replace("\n", " ") for h in hits[:3])

open(dst_path, "w", encoding="utf-8").write(s)
print("yazıldı:", dst_path, len(s), "bayt")
