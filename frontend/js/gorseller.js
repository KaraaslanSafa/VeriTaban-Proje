/* Misafir ekranları için satır içi çizimler (internet bağlantısı gerekmez) */
const Gorsel = (function () {
  const kap = (renk1, renk2, ic, id) =>
    '<svg viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" aria-hidden="true">' +
    '<defs><linearGradient id="' + id + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="' + renk1 + '"/><stop offset="1" stop-color="' + renk2 + '"/></linearGradient></defs>' +
    '<rect width="320" height="180" fill="url(#' + id + ')"/>' + ic + "</svg>";

  /* ---------- Odalar ---------- */
  const pencere = (x, y, w, h) =>
    '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="6" fill="#fff"/>' +
    '<rect x="' + (x + 5) + '" y="' + (y + 5) + '" width="' + (w - 10) + '" height="' + (h - 10) + '" rx="3" fill="#bfe0fb"/>' +
    '<circle cx="' + (x + w - 22) + '" cy="' + (y + 24) + '" r="9" fill="#fde5a6"/>' +
    '<path d="M' + (x + 5) + ' ' + (y + h - 5) + 'l16-22 14 14 12-9 ' + (w - 52) + ' 17z" fill="#7fb5ea" opacity=".7"/>';
  const yatak = (x, y, w) =>
    '<rect x="' + x + '" y="' + (y - 34) + '" width="' + w + '" height="46" rx="8" fill="#8a5a3c"/>' +
    '<rect x="' + (x + 8) + '" y="' + (y - 4) + '" width="' + (w - 16) + '" height="36" rx="8" fill="#fff"/>' +
    '<rect x="' + (x + 8) + '" y="' + (y + 12) + '" width="' + (w - 16) + '" height="20" rx="8" fill="#2b7de0"/>' +
    '<rect x="' + (x + 16) + '" y="' + (y - 14) + '" width="' + ((w - 44) / 2) + '" height="16" rx="7" fill="#e9f2fc"/>' +
    '<rect x="' + (x + 28 + (w - 44) / 2) + '" y="' + (y - 14) + '" width="' + ((w - 44) / 2) + '" height="16" rx="7" fill="#e9f2fc"/>' +
    '<rect x="' + (x + 4) + '" y="' + (y + 32) + '" width="8" height="12" fill="#6b432a"/><rect x="' + (x + w - 12) + '" y="' + (y + 32) + '" width="8" height="12" fill="#6b432a"/>';
  const lamba = (x) =>
    '<rect x="' + (x - 14) + '" y="108" width="28" height="36" rx="4" fill="#b98258"/>' +
    '<rect x="' + (x - 2) + '" y="88" width="4" height="20" fill="#7a5a3c"/>' +
    '<path d="M' + (x - 16) + ' 88l8-22h16l8 22z" fill="#f5b942"/>';
  const zemin = '<rect y="140" width="320" height="40" fill="#e3d2bd"/><rect y="138" width="320" height="4" fill="#cdb797"/>';

  function oda(tipAdi, id) {
    const t = (tipAdi || "").toLowerCase();
    const suit = /suit|suite|deluxe|lüks|luks|kral/.test(t);
    const aile = /aile|family|üç|uc|3|dört|dort|4/.test(t);
    const tek = /tek|single/.test(t);
    let ic = zemin;
    if (suit) {
      ic += pencere(26, 26, 130, 90) + pencere(170, 26, 130, 90) +
        yatak(104, 124, 112) + lamba(78) + lamba(242) +
        '<rect x="14" y="116" width="58" height="26" rx="9" fill="#e8a92c"/><rect x="14" y="104" width="58" height="18" rx="8" fill="#f5c76a"/>';
      return kap("#e8f2fd", "#f6efe4", ic, id);
    }
    if (aile) {
      ic += pencere(120, 22, 80, 70) + yatak(22, 124, 108) + yatak(190, 124, 108) + lamba(160);
      return kap("#eaf4fd", "#f6efe4", ic, id);
    }
    if (tek) {
      ic += pencere(190, 26, 100, 80) + yatak(54, 124, 96) + lamba(188).replace(/188/g, "188");
      return kap("#eaf4fd", "#f6efe4", ic, id);
    }
    ic += pencere(30, 28, 100, 80) + yatak(110, 124, 130) + lamba(264);
    return kap("#eaf4fd", "#f6efe4", ic, id);
  }

  /* ---------- Hizmetler ---------- */
  const yer = '<ellipse cx="160" cy="150" rx="92" ry="10" fill="#0f2740" opacity=".08"/>';
  const HIZMET = {
    kahvalti: ["#fff3d6", "#ffe3a3",
      yer + '<circle cx="160" cy="98" r="52" fill="#fff"/><circle cx="160" cy="98" r="40" fill="#fdf3dc"/>' +
      '<ellipse cx="150" cy="92" rx="18" ry="16" fill="#fff"/><circle cx="150" cy="92" r="8" fill="#f5b942"/>' +
      '<path d="M174 78c10 0 18 8 18 18s-8 18-18 18z" fill="#c8573a"/><path d="M168 118c14 2 24-6 28-16" stroke="#7aa84e" stroke-width="5" fill="none" stroke-linecap="round"/>' +
      '<rect x="232" y="92" width="38" height="44" rx="8" fill="#2b7de0"/><path d="M270 100h10a8 8 0 0 1 0 22h-10" fill="none" stroke="#2b7de0" stroke-width="6"/>' +
      '<path d="M242 78c-6-8 6-12 0-20M256 78c-6-8 6-12 0-20" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" opacity=".9"/>'],
    camasir: ["#e4f1fd", "#c7e1fa",
      yer + '<rect x="108" y="34" width="104" height="112" rx="12" fill="#fff"/><rect x="108" y="34" width="104" height="22" rx="12" fill="#dbe9f6"/>' +
      '<circle cx="124" cy="45" r="4" fill="#2b7de0"/><circle cx="138" cy="45" r="4" fill="#f5b942"/>' +
      '<circle cx="160" cy="100" r="34" fill="#bcd6ef"/><circle cx="160" cy="100" r="26" fill="#7fb5ea"/><path d="M138 106c8-8 14 8 22 0s14 8 22 0v14a26 26 0 0 1-44 0z" fill="#2b7de0" opacity=".55"/>' +
      '<path d="M236 70l22-10 22 10-8 12-8-4v34h-28v-34l-8 4z" fill="#f5b942"/>'],
    spa: ["#e6f6ef", "#c9ebdc",
      yer + '<ellipse cx="160" cy="136" rx="70" ry="12" fill="#a9b6be"/><ellipse cx="160" cy="124" rx="52" ry="10" fill="#c5d0d6"/><ellipse cx="160" cy="112" rx="34" ry="8" fill="#dfe6ea"/>' +
      '<path d="M160 104c-34-4-52-26-56-44 26-2 48 12 56 44zM160 104c34-4 52-26 56-44-26-2-48 12-56 44z" fill="#5fb089"/><path d="M160 104c-14-12-20-34-4-52 16 18 10 40 4 52z" fill="#7cc7a2"/>' +
      '<circle cx="82" cy="56" r="6" fill="#fff" opacity=".8"/><circle cx="244" cy="76" r="8" fill="#fff" opacity=".8"/>'],
    minibar: ["#fdeee3", "#f9d8c2",
      yer + '<rect x="96" y="40" width="30" height="100" rx="10" fill="#2f8f5b"/><rect x="104" y="22" width="14" height="24" rx="4" fill="#2f8f5b"/><rect x="98" y="72" width="26" height="30" fill="#fff" opacity=".85"/>' +
      '<path d="M158 70h60l-8 70h-44z" fill="#fff" opacity=".9"/><path d="M162 96h52l-5 44h-42z" fill="#f5b942"/><circle cx="192" cy="88" r="6" fill="#fff"/><path d="M214 56l-18 26" stroke="#e0613f" stroke-width="5" stroke-linecap="round"/>' +
      '<rect x="236" y="92" width="42" height="48" rx="6" fill="#2b7de0"/><rect x="242" y="98" width="30" height="8" rx="3" fill="#fff" opacity=".7"/>'],
    transfer: ["#e5f0fd", "#cfe3f9",
      yer + '<rect y="132" width="320" height="30" fill="#8795a3"/><path d="M0 147h320" stroke="#fff" stroke-width="3" stroke-dasharray="22 16"/>' +
      '<path d="M70 118l16-34c3-6 8-10 15-10h74c8 0 14 4 19 10l22 24c10 2 14 8 14 18v8H70z" fill="#f5b942"/><path d="M96 112l12-24h52v24zM170 112V88h20l18 24z" fill="#cfe7fb"/>' +
      '<circle cx="110" cy="136" r="16" fill="#0f2740"/><circle cx="110" cy="136" r="7" fill="#c9d4de"/><circle cx="220" cy="136" r="16" fill="#0f2740"/><circle cx="220" cy="136" r="7" fill="#c9d4de"/>'],
    servis: ["#f3ecfb", "#e2d4f4",
      yer + '<ellipse cx="160" cy="126" rx="92" ry="12" fill="#c9ccd1"/><path d="M80 124c0-42 36-66 80-66s80 24 80 66z" fill="#eef0f3"/><path d="M96 122c4-30 28-48 64-48" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" opacity=".9"/>' +
      '<circle cx="160" cy="50" r="9" fill="#9aa3ad"/><rect x="60" y="128" width="200" height="10" rx="5" fill="#b8bcc2"/>'],
    otopark: ["#e7edf5", "#d3deeb",
      yer + '<rect x="60" y="136" width="200" height="8" fill="#8795a3"/><rect x="132" y="28" width="56" height="56" rx="10" fill="#2b7de0"/><path d="M150 72V44h12a10 10 0 0 1 0 20h-12" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>' +
      '<rect x="157" y="84" width="6" height="46" fill="#8795a3"/><path d="M196 132l10-22c2-4 6-6 10-6h40c5 0 9 2 12 6l10 14v8z" fill="#e0613f"/><circle cx="222" cy="134" r="9" fill="#0f2740"/><circle cx="268" cy="134" r="9" fill="#0f2740"/>'],
    genel: ["#e8f2fd", "#d2e6fa",
      yer + '<path d="M72 128a88 88 0 0 1 176 0z" fill="#f5b942"/><path d="M92 124a68 68 0 0 1 60-62" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round" opacity=".7"/>' +
      '<rect x="56" y="128" width="208" height="14" rx="7" fill="#1c5fb0"/><circle cx="160" cy="36" r="10" fill="#1c5fb0"/><rect x="156" y="42" width="8" height="12" fill="#1c5fb0"/>'],
  };
  function hizmetAnahtari(ad) {
    const t = (ad || "").toLowerCase();
    if (/kahvalt|yemek|restoran|akşam|aksam|öğle|ogle|breakfast/.test(t)) return "kahvalti";
    if (/çamaşır|camasir|ütü|utu|kuru temizleme|laundry/.test(t)) return "camasir";
    if (/spa|masaj|sauna|hamam|wellness/.test(t)) return "spa";
    if (/minibar|içecek|icecek|bar|kahve|su\b/.test(t)) return "minibar";
    if (/transfer|havaalan|havalimanı|taksi|araç|arac/.test(t)) return "transfer";
    if (/oda servis|servis|room/.test(t)) return "servis";
    if (/otopark|park|vale/.test(t)) return "otopark";
    return "genel";
  }
  let sayac = 0;
  function hizmet(ad) {
    const [a, b, ic] = HIZMET[hizmetAnahtari(ad)];
    return kap(a, b, ic, "g" + sayac++);
  }
  let osayac = 0;
  return { oda: (tip) => oda(tip, "o" + osayac++), hizmet, hizmetAnahtari };
})();
