/* Ortak yardımcılar: API çağrısı, oturum, bildirim, biçimleme.
   Tüm sayfalar bu dosyayı yükler. Sunucu frontend'i de sunduğu için adresler göreceli ("/api/..."). */
const Oturum = {
  jeton() { return localStorage.getItem("jeton"); },
  kullanici() {
    try { return JSON.parse(localStorage.getItem("kullanici")); } catch (e) { return null; }
  },
  kaydet(jeton, kullanici) {
    localStorage.setItem("jeton", jeton);
    localStorage.setItem("kullanici", JSON.stringify(kullanici));
  },
  temizle() { localStorage.removeItem("jeton"); localStorage.removeItem("kullanici"); },
};

const ROL_SAYFASI = { misafir: "misafir.html", resepsiyon: "resepsiyon.html", yonetici: "yonetici.html" };

/* İstek atar, JSON döndürür. Hata olursa Error fırlatır (mesaj API'nin "hata" alanıdır). */
async function api(yontem, yol, govde) {
  const baslik = {};
  const jeton = Oturum.jeton();
  if (jeton) baslik["Authorization"] = "Bearer " + jeton;
  const secenek = { method: yontem, headers: baslik };
  if (govde !== undefined) {
    baslik["Content-Type"] = "application/json";
    secenek.body = JSON.stringify(govde);
  }
  let yanit;
  try {
    yanit = await fetch(yol, secenek);
  } catch (e) {
    throw new Error("Sunucuya ulaşılamıyor. Sunucu çalışıyor mu?");
  }
  let veri = null;
  try { veri = await yanit.json(); } catch (e) { /* gövde yok */ }
  if (!yanit.ok) {
    // Oturum bittiyse giriş sayfasına dön (giriş denemesinin kendisi hariç)
    if (yanit.status === 401 && !yol.startsWith("/api/auth/login")) {
      Oturum.temizle();
      location.href = "index.html";
    }
    const hata = new Error((veri && veri.hata) || ("İstek başarısız (" + yanit.status + ")"));
    hata.durum = yanit.status;
    throw hata;
  }
  return veri;
}
const apiGet = (yol) => api("GET", yol);
const apiPost = (yol, govde) => api("POST", yol, govde === undefined ? {} : govde);
const apiPut = (yol, govde) => api("PUT", yol, govde);
const apiDelete = (yol) => api("DELETE", yol);

/* Sorgu dizesi: boş değerleri atar */
function sorgu(nesne) {
  const p = new URLSearchParams();
  Object.entries(nesne).forEach(([k, v]) => { if (v !== undefined && v !== null && v !== "") p.set(k, v); });
  const s = p.toString();
  return s ? "?" + s : "";
}

/* Bildirim (sağ alt köşe) */
function bildir(mesaj, tur) {
  let kap = document.getElementById("bildirimler");
  if (!kap) { kap = document.createElement("div"); kap.id = "bildirimler"; document.body.appendChild(kap); }
  const d = document.createElement("div");
  d.className = "bildirim " + (tur || "");
  d.textContent = mesaj;
  kap.appendChild(d);
  setTimeout(() => d.remove(), tur === "hata" ? 6000 : 3500);
}
const basari = (m) => bildir(m, "basari");
const hataGoster = (e) => bildir(e && e.message ? e.message : String(e), "hata");

/* Güvenli HTML: kullanıcı verisini innerHTML'e koyarken kullan */
function kacis(deger) {
  return String(deger === null || deger === undefined ? "" : deger)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

/* Biçimleme */
const paraBicim = new Intl.NumberFormat("tr-TR", { style: "currency", currency: "TRY" });
const para = (x) => (x === null || x === undefined || x === "") ? "-" : paraBicim.format(Number(x));
function tarih(x) {
  if (!x) return "-";
  const d = new Date(x);
  return isNaN(d) ? String(x) : d.toLocaleDateString("tr-TR");
}
function tarihSaat(x) {
  if (!x) return "-";
  const d = new Date(x);
  return isNaN(d) ? String(x) : d.toLocaleString("tr-TR", { dateStyle: "short", timeStyle: "short" });
}
function bugunISO(ekGun) {
  const d = new Date(Date.now() + (ekGun || 0) * 86400000);
  return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
}
function durumRozeti(d) { return '<span class="durum ' + kacis(d) + '">' + kacis(d) + "</span>"; }

/* Tablo üretici: sutunlar = [{baslik, alan | goster(satir)->html, sag}] */
function tabloYap(sutunlar, satirlar, bosMesaj) {
  if (!satirlar || satirlar.length === 0) return '<div class="bos-mesaj">' + kacis(bosMesaj || "Kayıt yok.") + "</div>";
  let h = '<div class="tablo-kap"><table><thead><tr>';
  sutunlar.forEach((s) => { h += "<th" + (s.sag ? ' class="sag"' : "") + ">" + kacis(s.baslik) + "</th>"; });
  h += "</tr></thead><tbody>";
  satirlar.forEach((r) => {
    h += "<tr>";
    sutunlar.forEach((s) => {
      const v = s.goster ? s.goster(r) : kacis(r[s.alan]);
      h += "<td" + (s.sag ? ' class="sag"' : "") + ">" + v + "</td>";
    });
    h += "</tr>";
  });
  return h + "</tbody></table></div>";
}

/* Menü ikonları (24x24, çizgi stili) */
const IKON = {
  rapor: '<path d="M3 3v18h18"/><path d="M7 15v3M12 9v9M17 5v13"/>',
  pano: '<rect x="3" y="3" width="7.5" height="7.5" rx="2"/><rect x="13.5" y="3" width="7.5" height="7.5" rx="2"/><rect x="3" y="13.5" width="7.5" height="7.5" rx="2"/><rect x="13.5" y="13.5" width="7.5" height="7.5" rx="2"/>',
  bugun: '<rect x="3" y="5" width="18" height="16" rx="2.5"/><path d="M3 10h18M8 3v4M16 3v4M9 15.5l2 2 4-4"/>',
  rezervasyonlar: '<rect x="5" y="5" width="14" height="16" rx="2.5"/><path d="M9 3h6v4H9zM9 12h6M9 16h4"/>',
  konaklamalar: '<path d="M3 19V8M21 19v-6a3 3 0 0 0-3-3h-7v5M3 15h18"/><circle cx="7" cy="11.5" r="1.8"/>',
  misafirler: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.5-3.5 3.2-5.5 6.5-5.5s6 2 6.5 5.5"/><path d="M16 5a3.2 3.2 0 0 1 0 6M18 14.8c2 .6 3.2 2.3 3.5 5.2"/>',
  temizlik: '<path d="M12 3l1.8 4.7 4.7 1.8-4.7 1.8L12 16l-1.8-4.7L5.5 9.5l4.7-1.8z"/><path d="M19 15l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8z"/>',
  odalar: '<path d="M6 21V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v17M3 21h18"/><circle cx="14.5" cy="12.5" r=".9"/>',
  tipler: '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
  sezonlar: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  hizmetler: '<path d="M4 19h16M5 16a7 7 0 0 1 14 0z"/><path d="M12 6v2M10 6h4"/>',
  personel: '<rect x="3" y="5" width="18" height="14" rx="2.5"/><circle cx="9" cy="11" r="2.2"/><path d="M5.5 16c.5-1.7 1.9-2.5 3.5-2.5s3 .8 3.5 2.5M15 10h3.5M15 14h3.5"/>',
  loglar: '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/>',
  ara: '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4-4"/>',
  cikis: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9"/>',
};
const ikonSvg = (ad) => '<svg viewBox="0 0 24 24" aria-hidden="true">' + (IKON[ad] || IKON.pano) + "</svg>";

/* Kenar menüye düğme / ayırıcı ekler */
function navEkle(ad, etiket) {
  const d = document.createElement("button");
  d.dataset.sekme = ad;
  d.dataset.etiket = etiket;
  d.setAttribute("aria-label", etiket);
  d.innerHTML = ikonSvg(ad) + '<span class="et"></span>';
  d.querySelector(".et").textContent = etiket;
  document.querySelector(".sekmeler").appendChild(d);
}
function navAyirac() {
  const d = document.createElement("div");
  d.className = "ayirac";
  document.querySelector(".sekmeler").appendChild(d);
}

/* Korumalı sayfaların başlangıcı: rol kontrolü, avatar, çıkış */
function sayfaBaslat(izinliRol) {
  const k = Oturum.kullanici();
  if (!Oturum.jeton() || !k) { location.href = "index.html"; return null; }
  if (k.rol !== izinliRol) { location.href = ROL_SAYFASI[k.rol] || "index.html"; return null; }
  const rolAdi = { misafir: "Misafir", resepsiyon: "Resepsiyon", yonetici: "Yönetici" }[k.rol] || k.rol;
  const avatar = document.getElementById("avatar");
  if (avatar) {
    avatar.textContent = (k.kullanici_adi || "?").charAt(0).toUpperCase();
    const profil = document.createElement("div");
    profil.className = "profil";
    avatar.replaceWith(profil);
    profil.appendChild(avatar);
    const kisi = document.createElement("div");
    kisi.className = "kisi";
    const ad = document.createElement("b"); ad.textContent = k.kullanici_adi;
    const rl = document.createElement("small"); rl.textContent = rolAdi;
    kisi.append(ad, rl);
    profil.appendChild(kisi);
  }
  const cikis = document.getElementById("cikis");
  if (cikis) cikis.insertAdjacentHTML("beforeend", '<span class="et">Çıkış yap</span>');
  if (cikis) cikis.onclick = () => { Oturum.temizle(); location.href = "index.html"; };
  return k;
}

/* Sekme geçişi: <div class="sekmeler"><button data-sekme="x"> ... <section id="sekme-x"> */
function sekmeleriKur(acilis) {
  const dugmeler = document.querySelectorAll(".sekmeler button");
  function ac(ad) {
    dugmeler.forEach((b) => b.classList.toggle("aktif", b.dataset.sekme === ad));
    document.querySelectorAll("[id^=sekme-]").forEach((s) => s.classList.toggle("gizli", s.id !== "sekme-" + ad));
    document.dispatchEvent(new CustomEvent("sekme-acildi", { detail: ad }));
  }
  dugmeler.forEach((b) => (b.onclick = () => ac(b.dataset.sekme)));
  ac(acilis || dugmeler[0].dataset.sekme);
}

/* Düğmeyi işlem boyunca kilitle */
async function kilitle(dugme, is) {
  dugme.disabled = true;
  try { return await is(); } catch (e) { hataGoster(e); } finally { dugme.disabled = false; }
}
