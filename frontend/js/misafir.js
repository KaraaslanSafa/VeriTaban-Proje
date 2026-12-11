/* Misafir ekranları: oda arama + rezervasyon, rezervasyonlarım (iptal), konaklamalarım (hesap) */
(function () {
  sayfaBaslat("misafir");
  const $ = (id) => document.getElementById(id);

  const DURUM_ADI = { beklemede: "Beklemede", onayli: "Onaylı", tamamlandi: "Tamamlandı", iptal: "İptal" };
  const durumYazi = (d) => '<span class="durum ' + kacis(d) + '">' + kacis(DURUM_ADI[d] || d) + "</span>";

  // ---------- 1) Oda ara ----------
  let sonAramaOdalari = [];
  let sonArama = null;

  function tarihleriHazirla() {
    $("a-giris").min = bugunISO(0);
    $("a-giris").value = bugunISO(1);
    $("a-cikis").min = bugunISO(1);
    $("a-cikis").value = bugunISO(3);
  }
  $("a-giris").onchange = () => {
    const g = $("a-giris").value;
    if (!g) return;
    const yarin = new Date(new Date(g).getTime() + 86400000).toISOString().slice(0, 10);
    $("a-cikis").min = yarin;
    if ($("a-cikis").value <= g) $("a-cikis").value = yarin;
  };

  async function tipleriYukle() {
    try {
      const v = await apiGet("/api/oda-tipleri");
      v.oda_tipleri.forEach((t) => {
        const o = document.createElement("option");
        o.value = t.tip_id;
        o.textContent = t.tip_adi + " (" + t.kapasite + " kişilik)";
        $("a-tip").appendChild(o);
      });
    } catch (e) { hataGoster(e); }
  }

  $("ara-form").onsubmit = (e) => {
    e.preventDefault();
    kilitle($("ara-dugme"), async () => {
      const g = $("a-giris").value, c = $("a-cikis").value;
      const v = await apiGet("/api/odalar/bos" + sorgu({
        giris: g, cikis: c, tip_id: $("a-tip").value, kisi: $("a-kisi").value }));
      sonAramaOdalari = v.odalar;
      sonArama = { giris: v.giris, cikis: v.cikis, kisi: Number($("a-kisi").value) || 1, gece: v.gece_sayisi };
      $("ara-sonuc-bolum").classList.remove("gizli");
      $("ara-baslik").textContent = v.oda_sayisi + " müsait oda · " + tarih(v.giris) + " – " + tarih(v.cikis) + " (" + v.gece_sayisi + " gece)";
      $("ara-sonuc").innerHTML = tabloYap([
        { baslik: "Oda", goster: (o) => "<b>" + kacis(o.oda_no) + "</b>" },
        { baslik: "Tip", alan: "tip_adi" },
        { baslik: "Kat", alan: "kat" },
        { baslik: "Kapasite", goster: (o) => kacis(o.kapasite) + " kişi" },
        { baslik: "Açıklama", goster: (o) => kacis(o.aciklama || "") },
        { baslik: "Toplam tutar", sag: true, goster: (o) => "<b>" + para(o.toplam_tutar) + "</b>" },
        { baslik: "", sag: true, goster: (o) => '<button class="btn kucuk" data-rez="' + o.oda_id + '">Rezervasyon yap</button>' },
      ], v.odalar, "Bu tarihlerde uygun oda bulunamadı. Tarihleri veya oda tipini değiştirmeyi deneyin.");
    });
  };

  $("ara-sonuc").onclick = (e) => {
    const d = e.target.closest("button[data-rez]");
    if (!d) return;
    const oda = sonAramaOdalari.find((o) => String(o.oda_id) === d.dataset.rez);
    if (!oda || !sonArama) return;
    if (sonArama.kisi > oda.kapasite) {
      hataGoster(new Error("Bu oda en fazla " + oda.kapasite + " kişilik."));
      return;
    }
    const onay = confirm("Oda " + oda.oda_no + " (" + oda.tip_adi + ")\n" +
      tarih(sonArama.giris) + " – " + tarih(sonArama.cikis) + " · " + sonArama.kisi + " kişi\n" +
      "Toplam: " + para(oda.toplam_tutar) + "\n\nRezervasyon oluşturulsun mu?");
    if (!onay) return;
    kilitle(d, async () => {
      await apiPost("/api/rezervasyonlar", {
        oda_id: oda.oda_id, giris_tarihi: sonArama.giris, cikis_tarihi: sonArama.cikis, kisi_sayisi: sonArama.kisi });
      basari("Rezervasyon oluşturuldu. Resepsiyon onayını bekliyor.");
      $("ara-sonuc-bolum").classList.add("gizli");
      sekmeAc("rezervasyonlar");
    });
  };

  // ---------- 2) Rezervasyonlarım ----------
  async function rezervasyonlariYukle() {
    const kutu = $("rez-liste");
    kutu.innerHTML = '<div class="bos-mesaj">Yükleniyor…</div>';
    try {
      const v = await apiGet("/api/rezervasyonlar/benim" + sorgu({ durum: $("r-durum").value }));
      const bugun = bugunISO(0);
      kutu.innerHTML = tabloYap([
        { baslik: "No", alan: "rezervasyon_id" },
        { baslik: "Oda", goster: (r) => "<b>" + kacis(r.oda_no) + "</b>" },
        { baslik: "Giriş", goster: (r) => tarih(r.giris_tarihi) },
        { baslik: "Çıkış", goster: (r) => tarih(r.cikis_tarihi) },
        { baslik: "Kişi", alan: "kisi_sayisi" },
        { baslik: "Durum", goster: (r) => durumYazi(r.durum) },
        { baslik: "", sag: true, goster: (r) => {
            const iptalEdilebilir = (r.durum === "beklemede" || r.durum === "onayli") && String(r.giris_tarihi).slice(0, 10) > bugun;
            return iptalEdilebilir ? '<button class="btn kucuk ikincil" data-iptal="' + r.rezervasyon_id + '">İptal et</button>' : "";
        } },
      ], v.rezervasyonlar, "Henüz rezervasyonunuz yok. \"Oda ara\" sayfasından yeni rezervasyon yapabilirsiniz.");
    } catch (e) { kutu.innerHTML = '<div class="bos-mesaj">' + kacis(e.message) + "</div>"; }
  }
  $("r-durum").onchange = rezervasyonlariYukle;
  $("rez-liste").onclick = (e) => {
    const d = e.target.closest("button[data-iptal]");
    if (!d) return;
    if (!confirm("Rezervasyon " + d.dataset.iptal + " iptal edilsin mi?")) return;
    kilitle(d, async () => {
      await apiPost("/api/rezervasyonlar/" + d.dataset.iptal + "/iptal");
      basari("Rezervasyon iptal edildi.");
      await rezervasyonlariYukle();
    });
  };

  // ---------- 3) Konaklamalarım ----------
  async function konaklamalariYukle() {
    const kutu = $("kon-liste");
    $("kon-detay-bolum").classList.add("gizli");
    kutu.innerHTML = '<div class="bos-mesaj">Yükleniyor…</div>';
    try {
      const v = await apiGet("/api/konaklamalar/benim" + sorgu({ durum: $("k-durum").value }));
      kutu.innerHTML = tabloYap([
        { baslik: "No", alan: "konaklama_id" },
        { baslik: "Oda", goster: (k) => "<b>" + kacis(k.oda_no) + "</b>" },
        { baslik: "Giriş", goster: (k) => tarihSaat(k.gercek_giris) },
        { baslik: "Çıkış", goster: (k) => k.gercek_cikis ? tarihSaat(k.gercek_cikis) : '<span class="durum temizlikte">Devam ediyor</span>' },
        { baslik: "", sag: true, goster: (k) => '<button class="btn kucuk ikincil" data-hesap="' + k.konaklama_id + '">Hesap</button>' },
      ], v.konaklamalar, "Henüz konaklama kaydınız yok.");
    } catch (e) { kutu.innerHTML = '<div class="bos-mesaj">' + kacis(e.message) + "</div>"; }
  }
  $("k-durum").onchange = konaklamalariYukle;
  $("kon-liste").onclick = (e) => {
    const d = e.target.closest("button[data-hesap]");
    if (!d) return;
    kilitle(d, async () => {
      const v = await apiGet("/api/konaklamalar/benim/" + d.dataset.hesap);
      const h = v.hesap;
      $("kon-detay-baslik").textContent = "Oda " + v.konaklama.oda_no + " · hesap" + (v.hesap_kesin ? "" : " (tahmini, çıkış yapılınca kesinleşir)");
      $("kon-detay").innerHTML =
        '<div class="ozet">' +
        "<div><b>" + para(h.oda_tutari) + "</b><span>Oda tutarı</span></div>" +
        "<div><b>" + para(h.hizmet_tutari) + "</b><span>Hizmetler</span></div>" +
        "<div><b>" + para(h.toplam_tutar) + "</b><span>Toplam</span></div>" +
        "<div><b>" + para(h.odenen_tutar) + "</b><span>Ödenen</span></div>" +
        "<div><b>" + para(h.kalan_tutar) + "</b><span>Kalan</span></div></div>" +
        "<h3 style='margin-top:1rem'>Aldığınız hizmetler</h3>" +
        tabloYap([
          { baslik: "Hizmet", alan: "hizmet_adi" }, { baslik: "Adet", alan: "adet" },
          { baslik: "Birim fiyat", sag: true, goster: (x) => para(x.birim_fiyat) },
          { baslik: "Tutar", sag: true, goster: (x) => para(x.tutar) },
        ], v.hizmetler, "Ek hizmet alınmadı.") +
        "<h3 style='margin-top:1.4rem'>Ödemeler</h3>" +
        tabloYap([
          { baslik: "Tarih", goster: (x) => tarihSaat(x.tarih) }, { baslik: "Tür", alan: "odeme_turu" },
          { baslik: "Tutar", sag: true, goster: (x) => para(x.tutar) },
        ], v.odemeler, "Henüz ödeme yok.");
      $("kon-detay-bolum").classList.remove("gizli");
      $("kon-detay-bolum").scrollIntoView({ behavior: "smooth", block: "start" });
    });
  };

  // ---------- Sekme akışı ----------
  function sekmeAc(ad) { document.querySelector('.sekmeler button[data-sekme="' + ad + '"]').click(); }
  document.addEventListener("sekme-acildi", (e) => {
    if (e.detail === "rezervasyonlar") rezervasyonlariYukle();
    if (e.detail === "konaklamalar") konaklamalariYukle();
  });
  tarihleriHazirla();
  tipleriYukle();
  sekmeleriKur("ara");
})();
