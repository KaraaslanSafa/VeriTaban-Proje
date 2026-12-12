/* Misafir ekranları: oda arama + rezervasyon, rezervasyonlarım (iptal), konaklamalarım (hesap) */
(function () {
  sayfaBaslat("misafir");
  navEkle("ara", "Oda ara");
  navEkle("hizmetler", "Hizmetler");
  navEkle("rezervasyonlar", "Rezervasyonlarım");
  navEkle("konaklamalar", "Konaklamalarım");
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
      $("ara-sonuc").innerHTML = v.odalar.length
        ? '<div class="kart-izgara">' + v.odalar.map((o) =>
            '<article class="oda-kart"><div class="gorsel-kutu">' + Gorsel.oda(o.tip_adi) + '<span class="etiket">' + kacis(o.tip_adi) + "</span></div>" +
            '<div class="kart-ic"><div class="kart-ust"><h3>Oda ' + kacis(o.oda_no) + '</h3><span class="soluk">' + kacis(o.kat) + ". kat · " + kacis(o.kapasite) + " kişilik</span></div>" +
            (o.aciklama ? '<p class="soluk">' + kacis(o.aciklama) + "</p>" : "") +
            '<div class="kart-alt"><div><small>Toplam (' + v.gece_sayisi + ' gece)</small><b>' + para(o.toplam_tutar) + '</b></div>' +
            '<button class="btn kucuk" data-rez="' + o.oda_id + '">Rezervasyon yap</button></div></div></article>').join("") + "</div>"
        : '<div class="bos-mesaj">Bu tarihlerde uygun oda bulunamadı. Tarihleri veya oda tipini değiştirmeyi deneyin.</div>';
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
      let rez = null;
      try {
        const r = await apiGet("/api/rezervasyonlar/benim" + sorgu({ limit: 200 }));
        rez = (r.rezervasyonlar || []).find((x) => x.rezervasyon_id === v.konaklama.rezervasyon_id) || null;
      } catch (e) { /* rezervasyon bilgisi olmadan da hesap gösterilir */ }
      const h = v.hesap, k = v.konaklama;
      const gun = (a, b) => Math.round((new Date(String(b).slice(0, 10)) - new Date(String(a).slice(0, 10))) / 86400000);
      const gece = rez ? gun(rez.giris_tarihi, rez.cikis_tarihi) : null;
      const toplam = Number(h.toplam_tutar) || 0, odenen = Number(h.odenen_tutar) || 0;
      const yuzde = toplam > 0 ? Math.min(100, Math.round((odenen / toplam) * 100)) : 0;
      const bilgi = (et, de) => "<div><span>" + et + "</span><b>" + de + "</b></div>";
      $("kon-detay-baslik").textContent = "Oda " + k.oda_no + " · hesap";
      $("kon-detay").innerHTML =
        '<div class="hesap-baslik"><span class="durum ' + (v.hesap_kesin ? "bos" : "temizlikte") + '">' +
        (v.hesap_kesin ? "Hesap kesinleşti" : "Tahmini hesap · çıkış yapılınca kesinleşir") + "</span></div>" +
        '<div class="bilgi-izgara">' +
        bilgi("Konaklama no", "#" + kacis(k.konaklama_id)) +
        bilgi("Giriş yapılan", tarihSaat(k.gercek_giris)) +
        bilgi(k.gercek_cikis ? "Çıkış yapılan" : "Planlanan çıkış", k.gercek_cikis ? tarihSaat(k.gercek_cikis) : (rez ? tarih(rez.cikis_tarihi) : "-")) +
        bilgi("Gece sayısı", gece !== null ? gece + " gece" : "-") +
        (rez ? bilgi("Kişi sayısı", kacis(rez.kisi_sayisi) + " kişi") : "") +
        (gece ? bilgi("Ortalama gecelik", para(Number(h.oda_tutari) / gece)) : "") +
        "</div>" +
        '<h3 class="alt-baslik">Hesap dökümü</h3>' +
        '<div class="dokum">' +
        '<div class="dokum-satir"><span>Oda konaklaması' + (gece ? " (" + gece + " gece)" : "") + "</span><b>" + para(h.oda_tutari) + "</b></div>" +
        v.hizmetler.map((x) => '<div class="dokum-satir"><span>' + kacis(x.hizmet_adi) + " × " + kacis(x.adet) +
          ' <small>(' + para(x.birim_fiyat) + " birim)</small></span><b>" + para(x.tutar) + "</b></div>").join("") +
        '<div class="dokum-satir ara"><span>Toplam</span><b>' + para(h.toplam_tutar) + "</b></div>" +
        '<div class="dokum-satir"><span>Ödenen</span><b class="yesil">− ' + para(h.odenen_tutar) + "</b></div>" +
        '<div class="dokum-satir son"><span>Kalan borç</span><b>' + para(h.kalan_tutar) + "</b></div></div>" +
        '<div class="ilerleme" title="Ödeme durumu"><div style="width:' + yuzde + '%"></div></div>' +
        '<p class="soluk" style="margin:.3rem 0 0">Ödenen: %' + yuzde + " (" + para(h.odenen_tutar) + " / " + para(h.toplam_tutar) + ")</p>" +
        '<h3 class="alt-baslik">Aldığınız hizmetler</h3>' +
        tabloYap([
          { baslik: "Hizmet", alan: "hizmet_adi" }, { baslik: "Adet", alan: "adet" },
          { baslik: "Birim fiyat", sag: true, goster: (x) => para(x.birim_fiyat) },
          { baslik: "Tutar", sag: true, goster: (x) => para(x.tutar) },
        ], v.hizmetler, "Ek hizmet alınmadı. \"Hizmetler\" sekmesinden hizmet alabilirsiniz.") +
        '<h3 class="alt-baslik">Ödemeler</h3>' +
        tabloYap([
          { baslik: "Tarih", goster: (x) => tarihSaat(x.tarih) },
          { baslik: "Tür", goster: (x) => x.odeme_turu === "nakit" ? "Nakit" : x.odeme_turu === "kart" ? "Kart" : kacis(x.odeme_turu) },
          { baslik: "Tutar", sag: true, goster: (x) => para(x.tutar) },
        ], v.odemeler, "Henüz ödeme yok. Ödemeler resepsiyonda alınır.");
      $("kon-detay-bolum").classList.remove("gizli");
      $("kon-detay-bolum").scrollIntoView({ behavior: "smooth", block: "start" });
    });
  };

  // ---------- Hizmetler ----------
  let hizmetKatalog = null;
  let acikKonaklamalar = [];

  function hizmetKartlari() {
    const kutu = $("hizmet-liste");
    const alabilir = acikKonaklamalar.length > 0;
    kutu.innerHTML = hizmetKatalog.length ? hizmetKatalog.map((h) =>
      '<article class="oda-kart"><div class="gorsel-kutu">' + Gorsel.hizmet(h.hizmet_adi) + "</div>" +
      '<div class="kart-ic"><div class="kart-ust"><h3>' + kacis(h.hizmet_adi) + "</h3></div>" +
      '<div class="kart-alt"><div><small>Birim fiyat</small><b>' + para(h.birim_fiyat) + "</b></div>" +
      '<div class="adet-al"><input type="number" min="1" max="20" value="1" aria-label="Adet" id="adet-' + h.hizmet_id + '">' +
      '<button class="btn kucuk" data-al="' + h.hizmet_id + '"' + (alabilir ? "" : " disabled") + ">Hizmet al</button></div></div></div></article>").join("")
      : '<div class="bos-mesaj">Şu an listelenen ek hizmet yok.</div>';
  }

  async function hizmetleriYukle() {
    const kutu = $("hizmet-liste");
    if (!hizmetKatalog) kutu.innerHTML = '<div class="bos-mesaj">Yükleniyor…</div>';
    try {
      const [katalog, kon] = await Promise.all([
        apiGet("/api/ek-hizmetler"),
        apiGet("/api/konaklamalar/benim" + sorgu({ durum: "acik" })),
      ]);
      hizmetKatalog = katalog.hizmetler || [];
      acikKonaklamalar = kon.konaklamalar || [];
      const sec = $("h-konaklama");
      const onceki = sec.value;
      sec.innerHTML = acikKonaklamalar.map((k) =>
        '<option value="' + k.konaklama_id + '">Oda ' + kacis(k.oda_no) + " · giriş " + tarihSaat(k.gercek_giris) + "</option>").join("");
      if (onceki && acikKonaklamalar.some((k) => String(k.konaklama_id) === onceki)) sec.value = onceki;
      sec.disabled = acikKonaklamalar.length === 0;
      if (!acikKonaklamalar.length) sec.innerHTML = '<option value="">Şu an açık konaklamanız yok</option>';
      $("h-not").textContent = acikKonaklamalar.length
        ? "Seçtiğiniz hizmet bu konaklamanın hesabına eklenir."
        : "Hizmet almak için resepsiyonda check-in yapılmış bir konaklamanız olmalı.";
      hizmetKartlari();
    } catch (e) { kutu.innerHTML = '<div class="bos-mesaj">' + kacis(e.message) + "</div>"; }
  }

  $("hizmet-liste").onclick = (e) => {
    const d = e.target.closest("button[data-al]");
    if (!d || d.disabled) return;
    const hizmet = hizmetKatalog.find((h) => String(h.hizmet_id) === d.dataset.al);
    const konId = $("h-konaklama").value;
    if (!hizmet || !konId) return;
    const adet = Math.max(1, Math.min(20, parseInt($("adet-" + hizmet.hizmet_id).value, 10) || 1));
    const oda = $("h-konaklama").selectedOptions[0].textContent.split(" · ")[0];
    if (!confirm(adet + " × " + hizmet.hizmet_adi + " (" + oda + ")\nTutar: " + para(Number(hizmet.birim_fiyat) * adet) + "\n\nHesabınıza eklensin mi?")) return;
    kilitle(d, async () => {
      await apiPost("/api/konaklamalar/benim/" + konId + "/hizmetler", { hizmet_id: hizmet.hizmet_id, adet });
      basari(hizmet.hizmet_adi + " hesabınıza eklendi.");
    });
  };

  // ---------- Sekme akışı ----------
  function sekmeAc(ad) { document.querySelector('.sekmeler button[data-sekme="' + ad + '"]').click(); }
  document.addEventListener("sekme-acildi", (e) => {
    if (e.detail === "hizmetler") hizmetleriYukle();
    if (e.detail === "rezervasyonlar") rezervasyonlariYukle();
    if (e.detail === "konaklamalar") konaklamalariYukle();
  });
  tarihleriHazirla();
  tipleriYukle();
  sekmeleriKur("ara");
})();
