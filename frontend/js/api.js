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

/* Korumalı sayfaların başlangıcı: rol kontrolü, üst çubuk, çıkış, sekmeler */
function sayfaBaslat(izinliRol) {
  const k = Oturum.kullanici();
  if (!Oturum.jeton() || !k) { location.href = "index.html"; return null; }
  if (k.rol !== izinliRol) { location.href = ROL_SAYFASI[k.rol] || "index.html"; return null; }
  const kisi = document.getElementById("kisi");
  if (kisi) kisi.textContent = k.kullanici_adi;
  const rol = document.getElementById("rol");
  if (rol) rol.textContent = { misafir: "Misafir", resepsiyon: "Resepsiyon", yonetici: "Yönetici" }[k.rol] || k.rol;
  const cikis = document.getElementById("cikis");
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
