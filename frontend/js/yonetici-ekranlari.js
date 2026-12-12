/* Yönetici ekranları: aylık rapor (grafikli), oda / oda tipi / sezon fiyatı / ek hizmet / personel yönetimi, işlem logları. */
const YoneticiEkranlari = (function () {
  const $ = (id) => document.getElementById(id);
  const AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"];

  function sekmeVeBolum(ad, etiket, baslik, aciklama, icerik) {
    navEkle(ad, etiket);
    const s = document.createElement("section");
    s.id = "sekme-" + ad;
    s.innerHTML = '<div class="baslik-alan"><h1>' + kacis(baslik) + "</h1><p>" + kacis(aciklama) + "</p></div>" + icerik;
    document.getElementById("icerik").appendChild(s);
  }
  const grupEtiketi = () => navAyirac();

  // ======================= Aylık rapor + grafik =======================
  /* Çizgi + alan grafiği: pürüzsüz (monoton) eğri, gradyanlı dolgu, noktalarda ipucu */
  function egriYolu(n) {
    if (n.length < 3) return n.map((p, i) => (i ? "L" : "M") + p.x + " " + p.y).join(" ");
    const k = n.length - 1, dx = [], m = [], t = [];
    for (let i = 0; i < k; i++) { dx[i] = n[i + 1].x - n[i].x; m[i] = (n[i + 1].y - n[i].y) / dx[i]; }
    t[0] = m[0]; t[k] = m[k - 1];
    for (let i = 1; i < k; i++) t[i] = m[i - 1] * m[i] <= 0 ? 0 : (m[i - 1] + m[i]) / 2;
    for (let i = 0; i < k; i++) {
      if (m[i] === 0) { t[i] = 0; t[i + 1] = 0; continue; }
      const a = t[i] / m[i], b = t[i + 1] / m[i], s = a * a + b * b;
      if (s > 9) { const c = 3 / Math.sqrt(s); t[i] = c * a * m[i]; t[i + 1] = c * b * m[i]; }
    }
    let d = "M" + n[0].x + " " + n[0].y;
    for (let i = 0; i < k; i++) {
      d += " C" + (n[i].x + dx[i] / 3) + " " + (n[i].y + (t[i] * dx[i]) / 3) + " " +
           (n[i + 1].x - dx[i] / 3) + " " + (n[i + 1].y - (t[i + 1] * dx[i]) / 3) + " " + n[i + 1].x + " " + n[i + 1].y;
    }
    return d;
  }
  function guzelTavan(en) {
    if (en <= 0) return 1;
    const us = Math.pow(10, Math.floor(Math.log10(en))), f = en / us;
    return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * us;
  }
  let grafikSayaci = 0;
  function cizgiGrafik(kap, veri, secenek) {
    const W = 560, H = 250, sol = 50, sag = 14, ust = 16, alt = 30;
    const tavan = secenek.sabitUst || guzelTavan(Math.max(...veri.map((v) => v.deger)));
    const adim = (W - sol - sag) / (veri.length - 1);
    const nokta = veri.map((v, i) => ({ x: sol + i * adim, y: H - alt - (H - ust - alt) * (v.deger / tavan) }));
    const yol = egriYolu(nokta), id = "gr" + ++grafikSayaci, taban = H - alt;
    let s = '<svg class="grafik" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="' + kacis(secenek.baslik) + '">' +
      '<defs><linearGradient id="' + id + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="' + secenek.renk + '" stop-opacity=".28"/>' +
      '<stop offset="1" stop-color="' + secenek.renk + '" stop-opacity="0"/></linearGradient></defs>';
    for (let i = 0; i <= 4; i++) {
      const y = ust + (H - ust - alt) * (1 - i / 4);
      s += '<line class="cizgi" x1="' + sol + '" x2="' + (W - sag) + '" y1="' + y + '" y2="' + y + '"/>' +
           '<text x="' + (sol - 8) + '" y="' + (y + 4) + '" text-anchor="end">' + kacis(secenek.eksen((tavan * i) / 4)) + "</text>";
    }
    s += '<path d="' + yol + " L" + nokta[nokta.length - 1].x + " " + taban + " L" + nokta[0].x + " " + taban + ' Z" fill="url(#' + id + ')"/>' +
         '<path d="' + yol + '" fill="none" stroke="' + secenek.renk + '" stroke-width="2.6" stroke-linecap="round"/>';
    veri.forEach((v, i) => {
      s += '<text x="' + nokta[i].x + '" y="' + (H - alt + 16) + '" text-anchor="middle">' + kacis(v.etiket.slice(0, 3)) + "</text>" +
           '<circle class="nokta" cx="' + nokta[i].x + '" cy="' + nokta[i].y + '" r="4" fill="' + secenek.renk + '"><title>' +
           kacis(v.etiket + ": " + secenek.format(v.deger)) + "</title></circle>";
    });
    kap.innerHTML = s + "</svg>";
  }

  async function raporYukle() {
    const kutu = $("rapor-icerik");
    const yil = Number($("rp-yil").value);
    kutu.innerHTML = '<div class="bos-mesaj">Yükleniyor…</div>';
    try {
      const aylar = await Promise.all(AYLAR.map((_, i) => apiGet("/api/raporlar/aylik" + sorgu({ yil: yil, ay: i + 1 }))));
      const toplamGelir = aylar.reduce((t, a) => t + Number(a.gelir), 0);
      const dolu = aylar.reduce((t, a) => t + Number(a.dolu_oda_gecesi), 0);
      const mumkun = aylar.reduce((t, a) => t + Number(a.mumkun_oda_gecesi), 0);
      const ortDoluluk = mumkun > 0 ? (dolu / mumkun) * 100 : 0;
      kutu.innerHTML =
        '<div class="bolum"><div class="ozet" style="margin:0"><div><b>' + para(toplamGelir) + "</b><span>" + yil + " yılı geliri</span></div>" +
        "<div><b>%" + ortDoluluk.toFixed(1).replace(".", ",") + "</b><span>Yıllık ortalama doluluk</span></div>" +
        "<div><b>" + dolu + "</b><span>Dolu oda-gecesi</span></div></div></div>" +
        '<div class="grafik-kap"><div class="bolum"><h3>Aylık gelir</h3><div id="gr-gelir"></div></div>' +
        '<div class="bolum"><h3>Aylık doluluk oranı</h3><div id="gr-doluluk"></div></div></div>' +
        '<div class="bolum">' + tabloYap([
          { baslik: "Ay", goster: (a) => "<b>" + AYLAR[a.ay - 1] + "</b>" },
          { baslik: "Oda sayısı", sag: true, alan: "toplam_oda" },
          { baslik: "Dolu oda-gecesi", sag: true, goster: (a) => kacis(a.dolu_oda_gecesi) + " / " + kacis(a.mumkun_oda_gecesi) },
          { baslik: "Doluluk", sag: true, goster: (a) => "%" + Number(a.doluluk_orani).toFixed(1).replace(".", ",") },
          { baslik: "Gelir", sag: true, goster: (a) => para(a.gelir) },
        ], aylar) + "</div>";
      cizgiGrafik($("gr-gelir"), aylar.map((a) => ({ etiket: AYLAR[a.ay - 1], deger: Number(a.gelir) })), {
        baslik: "Aylık gelir", renk: "#2b7de0", format: para, eksen: (d) => d >= 1000 ? Math.round(d / 1000) + " B" : String(Math.round(d)) });
      cizgiGrafik($("gr-doluluk"), aylar.map((a) => ({ etiket: AYLAR[a.ay - 1], deger: Number(a.doluluk_orani) })), {
        baslik: "Aylık doluluk", renk: "#e8a92c", sabitUst: 100,
        format: (d) => "%" + d.toFixed(1).replace(".", ","), eksen: (d) => "%" + Math.round(d) });
    } catch (e) { kutu.innerHTML = '<div class="bos-mesaj">' + kacis(e.message) + "</div>"; }
  }

  function kurRapor() {
    const yilSecenek = [];
    const bu = new Date().getFullYear();
    for (let y = bu + 1; y >= bu - 3; y--) yilSecenek.push('<option value="' + y + '"' + (y === bu ? " selected" : "") + ">" + y + "</option>");
    sekmeVeBolum("rapor", "Aylık rapor", "Aylık rapor", "Seçilen yılın her ayı için doluluk oranı ve gelir (sp_aylik_rapor prosedüründen).",
      '<div class="satir" style="margin:0 0 1.2rem"><div><label for="rp-yil">Yıl</label><select id="rp-yil">' +
      yilSecenek.join("") + '</select></div></div><div id="rapor-icerik"></div>');
    $("rp-yil").onchange = raporYukle;
    document.addEventListener("sekme-acildi", (e) => { if (e.detail === "rapor") raporYukle(); });
  }

  // ======================= Genel CRUD sekmesi =======================
  /* ayar: { ad, etiket, baslik, aciklama, yol, liste (cevap -> dizi), id, alanlar, sutunlar, ekEylem?, silOnay(satir) } */
  function crudKur(ayar) {
    const on = ayar.ad;
    let kayitlar = [];
    let duzenlenen = null;

    const alanHtml = (a) => {
      let girdi;
      if (a.tip === "secim") girdi = '<select id="' + on + "-" + a.ad + '"></select>';
      else girdi = '<input id="' + on + "-" + a.ad + '" type="' + (a.tip || "text") + '"' + (a.adim ? ' step="' + a.adim + '"' : "") +
        (a.min !== undefined ? ' min="' + a.min + '"' : "") + (a.gerekli ? " required" : "") + (a.ipucu ? ' placeholder="' + kacis(a.ipucu) + '"' : "") + ">";
      return '<div data-alan="' + a.ad + '"><label for="' + on + "-" + a.ad + '">' + kacis(a.etiket) + "</label>" + girdi + "</div>";
    };

    sekmeVeBolum(on, ayar.etiket, ayar.baslik, ayar.aciklama,
      '<div class="duzenle-kutu"><h3 id="' + on + '-form-baslik">Yeni kayıt</h3><form id="' + on + '-form"><div class="izgara">' +
      ayar.alanlar.map(alanHtml).join("") + '</div><div class="satir"><button class="btn" type="submit" id="' + on + '-kaydet">Kaydet</button>' +
      '<button class="btn ikincil gizli" type="button" id="' + on + '-vazgec">Vazgeç</button></div></form></div>' +
      '<div class="bolum"><div id="' + on + '-liste"></div></div>');

    async function secimleriDoldur() {
      for (const a of ayar.alanlar) {
        if (a.tip !== "secim") continue;
        const s = $(on + "-" + a.ad);
        const secenekler = typeof a.secenekler === "function" ? await a.secenekler() : a.secenekler;
        s.innerHTML = secenekler.map((x) => '<option value="' + kacis(x.deger) + '">' + kacis(x.etiket) + "</option>").join("");
      }
    }
    function formuSifirla() {
      duzenlenen = null;
      $(on + "-form").reset();
      $(on + "-form-baslik").textContent = "Yeni kayıt";
      $(on + "-kaydet").textContent = "Kaydet";
      $(on + "-vazgec").classList.add("gizli");
      ayar.alanlar.forEach((a) => { if (a.sadeceEkle) document.querySelector("#" + on + '-form [data-alan="' + a.ad + '"]').classList.remove("gizli"); });
    }
    function degerOku(a) {
      const ham = $(on + "-" + a.ad).value;
      if (a.tip === "number" || a.sayiSecim) return ham === "" ? "" : Number(ham);
      return ham.trim ? ham.trim() : ham;
    }
    async function listeYukle() {
      const kutu = $(on + "-liste");
      kutu.innerHTML = '<div class="bos-mesaj">Yükleniyor…</div>';
      try {
        await secimleriDoldur();
        kayitlar = ayar.liste(await apiGet(ayar.yol + (ayar.sorgu || "")));
        const sutunlar = ayar.sutunlar.concat([{ baslik: "", sag: true, goster: (r) =>
          (ayar.ekEylem ? ayar.ekEylem(r) : "") +
          '<button class="btn kucuk ikincil" data-duzenle="' + r[ayar.id] + '">Düzenle</button> ' +
          '<button class="btn kucuk tehlike" data-sil="' + r[ayar.id] + '">Sil</button>' }]);
        kutu.innerHTML = tabloYap(sutunlar, kayitlar, "Kayıt yok.");
      } catch (e) { kutu.innerHTML = '<div class="bos-mesaj">' + kacis(e.message) + "</div>"; }
    }

    $(on + "-vazgec").onclick = formuSifirla;
    $(on + "-form").onsubmit = (e) => {
      e.preventDefault();
      kilitle($(on + "-kaydet"), async () => {
        if (duzenlenen === null) {
          const govde = {};
          ayar.alanlar.forEach((a) => { const d = degerOku(a); if (d !== "" || a.gerekli) govde[a.ad] = d; });
          await apiPost(ayar.yol, govde);
          basari("Kayıt eklendi.");
        } else {
          const govde = {};
          ayar.alanlar.forEach((a) => {
            if (a.sadeceEkle) return;
            const d = degerOku(a);
            const eski = duzenlenen[a.ad] === null || duzenlenen[a.ad] === undefined ? "" : duzenlenen[a.ad];
            const ayni = (a.tip === "number" || a.sayiSecim) && d !== "" && eski !== ""
              ? Number(d) === Number(eski)
              : String(d) === String(eski).slice(0, a.tip === "date" ? 10 : undefined);
            if (!ayni) govde[a.ad] = d;
          });
          if (Object.keys(govde).length === 0) { bildir("Değişiklik yok."); formuSifirla(); return; }
          await apiPut(ayar.yol + "/" + duzenlenen[ayar.id], govde);
          basari("Kayıt güncellendi.");
        }
        formuSifirla();
        await listeYukle();
      });
    };
    $(on + "-liste").onclick = (e) => {
      const d = e.target.closest("button[data-duzenle]");
      if (d) {
        duzenlenen = kayitlar.find((r) => String(r[ayar.id]) === d.dataset.duzenle);
        ayar.alanlar.forEach((a) => {
          const girdi = $(on + "-" + a.ad), kutu = document.querySelector("#" + on + '-form [data-alan="' + a.ad + '"]');
          if (a.sadeceEkle) { kutu.classList.add("gizli"); return; }
          let v = duzenlenen[a.ad];
          v = v === null || v === undefined ? "" : v;
          if (a.tip === "date") v = String(v).slice(0, 10);
          if (a.tip === "secim" && ![...girdi.options].some((o) => o.value === String(v))) {
            const o = document.createElement("option"); o.value = v; o.textContent = v; girdi.appendChild(o);
          }
          girdi.value = v;
        });
        $(on + "-form-baslik").textContent = "Kaydı düzenle";
        $(on + "-kaydet").textContent = "Değişiklikleri kaydet";
        $(on + "-vazgec").classList.remove("gizli");
        $(on + "-form").scrollIntoView({ behavior: "smooth", block: "center" });
        return;
      }
      const s = e.target.closest("button[data-sil]");
      if (s) {
        const satir = kayitlar.find((r) => String(r[ayar.id]) === s.dataset.sil);
        if (!confirm(ayar.silOnay(satir))) return;
        kilitle(s, async () => { await apiDelete(ayar.yol + "/" + s.dataset.sil); basari("Kayıt silindi."); formuSifirla(); await listeYukle(); });
        return;
      }
      if (ayar.eylemler) ayar.eylemler(e, listeYukle);
    };
    document.addEventListener("sekme-acildi", (e) => { if (e.detail === on) listeYukle(); });
  }

  const tipSecenekleri = async () => (await apiGet("/api/oda-tipleri")).oda_tipleri.map((t) => ({ deger: t.tip_id, etiket: t.tip_adi }));

  // ======================= İşlem logları =======================
  function degisimOzeti(l) {
    const e = l.eski_deger || {}, y = l.yeni_deger || {};
    const kisa = (v) => (v === null || v === undefined ? "boş" : String(v));
    if (l.islem_turu === "UPDATE") {
      const f = Object.keys(y).filter((k) => String(e[k]) !== String(y[k]));
      return f.length ? f.map((k) => "<b>" + kacis(k) + "</b>: <s>" + kacis(kisa(e[k])) + "</s> → " + kacis(kisa(y[k]))).join("<br>") : "değişiklik yok";
    }
    const v = l.islem_turu === "INSERT" ? y : e;
    return Object.keys(v).map((k) => "<b>" + kacis(k) + "</b>: " + kacis(kisa(v[k]))).join(", ");
  }
  async function logYukle() {
    const kutu = $("log-liste");
    kutu.innerHTML = '<div class="bos-mesaj">Yükleniyor…</div>';
    try {
      const v = await apiGet("/api/islem-loglari" + sorgu({
        tablo: $("lg-tablo").value, islem: $("lg-islem").value, kayit_id: $("lg-kayit").value, limit: $("lg-limit").value }));
      kutu.innerHTML = '<div class="not">Toplam ' + v.toplam + " kayıttan " + v.kayitlar.length + " tanesi, en yeniden eskiye.</div>" + tabloYap([
        { baslik: "Zaman", goster: (l) => tarihSaat(l.islem_zamani) },
        { baslik: "Tablo", alan: "tablo_adi" },
        { baslik: "İşlem", goster: (l) => "<b>" + kacis(l.islem_turu) + "</b>" },
        { baslik: "Kayıt no", alan: "kayit_id" },
        { baslik: "Değişiklik", goster: (l) => '<span class="degisim">' + degisimOzeti(l) + "</span>" },
        { baslik: "DB kullanıcı", alan: "db_kullanici" },
      ], v.kayitlar, "Bu filtreyle log yok.");
    } catch (e) { kutu.innerHTML = '<div class="bos-mesaj">' + kacis(e.message) + "</div>"; }
  }

  function kurYonetim() {
    grupEtiketi("Yönetim");

    crudKur({ ad: "odalar", etiket: "Odalar", baslik: "Odalar", id: "oda_id", yol: "/api/odalar",
      aciklama: "Oda ekleyin, düzenleyin veya silin. Dolu ve temizlikteki durumlar check-in/out ile otomatik değişir; elle yalnızca boş ya da bakımda yapılabilir.",
      liste: (v) => v.odalar,
      alanlar: [
        { ad: "oda_no", etiket: "Oda no", gerekli: true },
        { ad: "kat", etiket: "Kat", tip: "number", gerekli: true },
        { ad: "tip_id", etiket: "Oda tipi", tip: "secim", sayiSecim: true, secenekler: tipSecenekleri },
        { ad: "durum", etiket: "Durum", tip: "secim", secenekler: [{ deger: "bos", etiket: "Boş" }, { deger: "bakimda", etiket: "Bakımda" }] },
      ],
      sutunlar: [
        { baslik: "Oda", goster: (o) => "<b>" + kacis(o.oda_no) + "</b>" }, { baslik: "Kat", alan: "kat" },
        { baslik: "Tip", alan: "tip_adi" }, { baslik: "Kapasite", goster: (o) => kacis(o.kapasite) + " kişi" },
        { baslik: "Durum", goster: (o) => durumRozeti(o.durum) },
      ],
      silOnay: (o) => "Oda " + o.oda_no + " silinsin mi?\n(Rezervasyonu olan oda silinemez, bakıma alın.)" });

    crudKur({ ad: "tipler", etiket: "Oda tipleri", baslik: "Oda tipleri", id: "tip_id", yol: "/api/oda-tipleri",
      aciklama: "Oda tipi ve temel gecelik fiyat. Odası veya sezon fiyatı olan tip silinemez.",
      liste: (v) => v.oda_tipleri,
      alanlar: [
        { ad: "tip_adi", etiket: "Tip adı", gerekli: true },
        { ad: "kapasite", etiket: "Kapasite (kişi)", tip: "number", min: 1, gerekli: true },
        { ad: "temel_fiyat", etiket: "Temel gecelik fiyat (TL)", tip: "number", min: 1, adim: "0.01", gerekli: true },
        { ad: "aciklama", etiket: "Açıklama" },
      ],
      sutunlar: [
        { baslik: "Tip", goster: (t) => "<b>" + kacis(t.tip_adi) + "</b>" }, { baslik: "Kapasite", goster: (t) => kacis(t.kapasite) + " kişi" },
        { baslik: "Temel fiyat", sag: true, goster: (t) => para(t.temel_fiyat) }, { baslik: "Açıklama", goster: (t) => kacis(t.aciklama || "") },
      ],
      silOnay: (t) => "'" + t.tip_adi + "' oda tipi silinsin mi?" });

    crudKur({ ad: "sezonlar", etiket: "Sezon fiyatları", baslik: "Sezon fiyatları", id: "sezon_id", yol: "/api/sezon-fiyatlari",
      aciklama: "Belirli tarih aralığında temel fiyatın yerine geçen gecelik fiyat. Aynı oda tipinde aralıklar çakışamaz.",
      liste: (v) => v.sezonlar,
      alanlar: [
        { ad: "tip_id", etiket: "Oda tipi", tip: "secim", sayiSecim: true, secenekler: tipSecenekleri },
        { ad: "baslangic_tarihi", etiket: "Başlangıç", tip: "date", gerekli: true },
        { ad: "bitis_tarihi", etiket: "Bitiş (dahil)", tip: "date", gerekli: true },
        { ad: "gecelik_fiyat", etiket: "Gecelik fiyat (TL)", tip: "number", min: 1, adim: "0.01", gerekli: true },
      ],
      sutunlar: [
        { baslik: "Oda tipi", goster: (s) => "<b>" + kacis(s.tip_adi) + "</b>" },
        { baslik: "Başlangıç", goster: (s) => tarih(s.baslangic_tarihi) }, { baslik: "Bitiş", goster: (s) => tarih(s.bitis_tarihi) },
        { baslik: "Gecelik fiyat", sag: true, goster: (s) => para(s.gecelik_fiyat) },
      ],
      silOnay: (s) => s.tip_adi + " için " + tarih(s.baslangic_tarihi) + " – " + tarih(s.bitis_tarihi) + " sezon fiyatı silinsin mi?" });

    crudKur({ ad: "hizmetler", etiket: "Ek hizmetler", baslik: "Ek hizmetler", id: "hizmet_id", yol: "/api/ek-hizmetler",
      aciklama: "Konaklamaya eklenebilen hizmetler ve birim fiyatları. Satılmış hizmet silinemez.",
      liste: (v) => v.hizmetler,
      alanlar: [
        { ad: "hizmet_adi", etiket: "Hizmet adı", gerekli: true },
        { ad: "birim_fiyat", etiket: "Birim fiyat (TL)", tip: "number", min: 1, adim: "0.01", gerekli: true },
      ],
      sutunlar: [{ baslik: "Hizmet", goster: (h) => "<b>" + kacis(h.hizmet_adi) + "</b>" }, { baslik: "Birim fiyat", sag: true, goster: (h) => para(h.birim_fiyat) }],
      silOnay: (h) => "'" + h.hizmet_adi + "' hizmeti silinsin mi?" });

    const GOREV = { resepsiyon: "Resepsiyon", kat_gorevlisi: "Kat görevlisi", yonetici: "Yönetici" };
    crudKur({ ad: "personel", etiket: "Personel", baslik: "Personel", id: "personel_id", yol: "/api/personel", sorgu: "?limit=200",
      aciklama: "Personel ekleyin. Resepsiyon ve yöneticiye e-posta ile parola verirseniz giriş hesabı da açılır; kat görevlisi sisteme girmez.",
      liste: (v) => v.personel,
      alanlar: [
        { ad: "ad", etiket: "Ad", gerekli: true }, { ad: "soyad", etiket: "Soyad", gerekli: true },
        { ad: "gorev", etiket: "Görev", tip: "secim", secenekler: Object.keys(GOREV).map((k) => ({ deger: k, etiket: GOREV[k] })) },
        { ad: "eposta", etiket: "Giriş e-postası (isteğe bağlı)", tip: "email", sadeceEkle: true },
        { ad: "parola", etiket: "Parola (en az 8, harf+rakam)", tip: "password", sadeceEkle: true },
      ],
      sutunlar: [
        { baslik: "Ad soyad", goster: (p) => "<b>" + kacis(p.ad + " " + p.soyad) + "</b>" },
        { baslik: "Görev", goster: (p) => kacis(GOREV[p.gorev] || p.gorev) },
        { baslik: "Giriş hesabı", goster: (p) => kacis(p.kullanici_adi || "yok") },
        { baslik: "İşe giriş", goster: (p) => tarih(p.ise_giris_tarihi) },
      ],
      ekEylem: (p) => (!p.kullanici_adi && p.gorev !== "kat_gorevlisi") ? '<button class="btn kucuk ikincil" data-hesap="' + p.personel_id + '">Hesap aç</button> ' : "",
      eylemler: (e, yenile) => {
        const h = e.target.closest("button[data-hesap]"); if (!h) return;
        const eposta = prompt("Giriş e-postası:"); if (!eposta) return;
        const parola = prompt("Parola (en az 8 karakter, harf ve rakam):"); if (!parola) return;
        kilitle(h, async () => { await apiPost("/api/personel/" + h.dataset.hesap + "/hesap", { eposta: eposta, parola: parola }); basari("Giriş hesabı açıldı."); await yenile(); });
      },
      silOnay: (p) => p.ad + " " + p.soyad + " silinsin mi? Giriş hesabı da silinir.\n(Check-in/out veya temizlik kaydı olan personel silinemez.)" });

    sekmeVeBolum("loglar", "İşlem logları", "İşlem logları",
      "Rezervasyon ve ödeme tablolarındaki her ekleme, güncelleme ve silme, veritabanındaki trigger'lar tarafından kaydedilir.",
      '<div class="bolum"><div class="satir" style="margin-top:0;margin-bottom:1rem">' +
      '<div><label for="lg-tablo">Tablo</label><select id="lg-tablo"><option value="">Hepsi</option><option value="rezervasyon">Rezervasyon</option><option value="odeme">Ödeme</option></select></div>' +
      '<div><label for="lg-islem">İşlem</label><select id="lg-islem"><option value="">Hepsi</option><option value="INSERT">INSERT</option><option value="UPDATE">UPDATE</option><option value="DELETE">DELETE</option></select></div>' +
      '<div><label for="lg-kayit">Kayıt no</label><input id="lg-kayit" type="number" min="1" style="width:7rem"></div>' +
      '<div><label for="lg-limit">Satır</label><select id="lg-limit"><option>25</option><option selected>50</option><option>100</option><option>200</option></select></div>' +
      '<button class="btn ikincil" id="lg-ara">Listele</button></div><div id="log-liste"></div></div>');
    $("lg-ara").onclick = logYukle;
    document.addEventListener("sekme-acildi", (e) => { if (e.detail === "loglar") logYukle(); });
  }

  return { kurRapor: kurRapor, kurYonetim: kurYonetim };
})();
