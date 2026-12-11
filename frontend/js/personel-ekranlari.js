/* Resepsiyon ekranları (yönetici de kullanır): oda panosu, bugün, rezervasyonlar,
   konaklamalar (hizmet, ödeme, check-out), misafirler, temizlik.
   Kullanım: PersonelEkranlari.kur();  sonra sekmeleriKur(...) */
const PersonelEkranlari = (function () {
  const $ = (id) => document.getElementById(id);
  const REZ_DURUM = { beklemede: "Beklemede", onayli: "Onaylı", tamamlandi: "Tamamlandı", iptal: "İptal" };
  const durumYazi = (d) => '<span class="durum ' + kacis(d) + '">' + kacis(REZ_DURUM[d] || d) + "</span>";
  const yoneticiMi = () => (Oturum.kullanici() || {}).rol === "yonetici";

  function sekmeVeBolum(ad, etiket, baslik, aciklama, icerik) {
    const dugme = document.createElement("button");
    dugme.dataset.sekme = ad;
    dugme.textContent = etiket;
    document.querySelector(".sekmeler").appendChild(dugme);
    const s = document.createElement("section");
    s.id = "sekme-" + ad;
    s.innerHTML = '<div class="baslik-alan"><h1>' + kacis(baslik) + "</h1><p>" + kacis(aciklama) + "</p></div>" + icerik;
    document.getElementById("icerik").appendChild(s);
  }
  function sekmeAc(ad) { document.querySelector('.sekmeler button[data-sekme="' + ad + '"]').click(); }

  // ============ Bugün ============
  async function bugunYukle() {
    const kutu = $("bugun-icerik");
    kutu.innerHTML = '<div class="bos-mesaj">Yükleniyor…</div>';
    try {
      const v = await apiGet("/api/raporlar/bugun-giris-cikis");
      const giris = v.hareketler.filter((h) => h.islem_turu === "GIRIS");
      const cikis = v.hareketler.filter((h) => h.islem_turu === "CIKIS");
      const ortak = [
        { baslik: "Misafir", goster: (h) => "<b>" + kacis(h.misafir) + "</b>" },
        { baslik: "Telefon", goster: (h) => kacis(h.telefon || "-") },
        { baslik: "Oda", goster: (h) => kacis(h.oda_no) },
        { baslik: "Giriş", goster: (h) => tarih(h.giris_tarihi) },
        { baslik: "Çıkış", goster: (h) => tarih(h.cikis_tarihi) },
      ];
      kutu.innerHTML =
        "<h2>Bugün gelecekler (" + giris.length + ")</h2>" +
        tabloYap(ortak.concat([{ baslik: "", sag: true, goster: (h) =>
          '<button class="btn kucuk" data-checkin="' + h.rezervasyon_id + '">Check-in</button>' }]),
          giris, "Bugün giriş yapacak onaylı rezervasyon yok.") +
        "<h2 style='margin-top:2rem'>Bugün ayrılacaklar (" + cikis.length + ")</h2>" +
        tabloYap(ortak.concat([{ baslik: "", sag: true, goster: (h) =>
          '<button class="btn kucuk ikincil" data-hesap="' + h.konaklama_id + '">Hesap ve check-out</button>' }]),
          cikis, "Bugün çıkış yapacak misafir yok.");
    } catch (e) { kutu.innerHTML = '<div class="bos-mesaj">' + kacis(e.message) + "</div>"; }
  }

  async function checkInYap(rezId, dugme) {
    await kilitle(dugme, async () => {
      const k = await apiPost("/api/konaklamalar/checkin", { rezervasyon_id: Number(rezId) });
      basari("Check-in yapıldı: oda " + k.oda_no + ".");
      await Promise.all([bugunYukle(), rezervasyonlariYukle()]);
    });
  }

  // ============ Rezervasyonlar ============
  async function rezervasyonlariYukle() {
    const kutu = $("rez-liste");
    kutu.innerHTML = '<div class="bos-mesaj">Yükleniyor…</div>';
    try {
      const v = await apiGet("/api/rezervasyonlar" + sorgu({
        durum: $("rz-durum").value, giris_baslangic: $("rz-bas").value, giris_bitis: $("rz-bit").value, limit: 50 }));
      const bugun = bugunISO(0);
      $("rez-sayi").textContent = v.toplam > v.rezervasyonlar.length
        ? "Toplam " + v.toplam + " kayıttan ilk " + v.rezervasyonlar.length + " tanesi gösteriliyor. Filtreyi daraltın."
        : v.toplam + " kayıt";
      kutu.innerHTML = tabloYap([
        { baslik: "No", alan: "rezervasyon_id" },
        { baslik: "Misafir", goster: (r) => kacis(r.misafir_adi || "") },
        { baslik: "Oda", goster: (r) => "<b>" + kacis(r.oda_no) + "</b>" },
        { baslik: "Giriş", goster: (r) => tarih(r.giris_tarihi) },
        { baslik: "Çıkış", goster: (r) => tarih(r.cikis_tarihi) },
        { baslik: "Kişi", alan: "kisi_sayisi" },
        { baslik: "Durum", goster: (r) => durumYazi(r.durum) },
        { baslik: "", sag: true, goster: (r) => {
            const g = String(r.giris_tarihi).slice(0, 10), c = String(r.cikis_tarihi).slice(0, 10);
            let h = "";
            if (r.durum === "beklemede" && g >= bugun) h += '<button class="btn kucuk" data-onayla="' + r.rezervasyon_id + '">Onayla</button> ';
            if (r.durum === "onayli" && g <= bugun && c > bugun) h += '<button class="btn kucuk" data-checkin="' + r.rezervasyon_id + '">Check-in</button> ';
            if (r.durum === "beklemede" || r.durum === "onayli") h += '<button class="btn kucuk ikincil" data-iptal="' + r.rezervasyon_id + '">İptal</button>';
            return h;
        } },
      ], v.rezervasyonlar, "Bu filtreyle rezervasyon bulunamadı.");
    } catch (e) { kutu.innerHTML = '<div class="bos-mesaj">' + kacis(e.message) + "</div>"; }
  }

  // --- Misafir adına rezervasyon ---
  let yrOdalar = [];
  async function yrMisafirAra() {
    const v = await apiGet("/api/misafirler" + sorgu({ ara: $("yr-ara").value.trim(), limit: 30 }));
    const s = $("yr-misafir");
    s.innerHTML = v.misafirler.length ? "" : '<option value="">Misafir bulunamadı</option>';
    v.misafirler.forEach((m) => {
      const o = document.createElement("option");
      o.value = m.misafir_id;
      o.textContent = m.ad + " " + m.soyad + " · " + (m.telefon || m.eposta);
      s.appendChild(o);
    });
  }
  async function yrOdaAra() {
    const v = await apiGet("/api/odalar/bos" + sorgu({
      giris: $("yr-giris").value, cikis: $("yr-cikis").value, kisi: $("yr-kisi").value }));
    yrOdalar = v.odalar;
    const s = $("yr-oda");
    s.innerHTML = v.odalar.length ? "" : '<option value="">Uygun oda yok</option>';
    v.odalar.forEach((o) => {
      const e = document.createElement("option");
      e.value = o.oda_id;
      e.textContent = o.oda_no + " · " + o.tip_adi + " · " + para(o.toplam_tutar) + " (" + o.gece_sayisi + " gece)";
      s.appendChild(e);
    });
  }
  async function yrOlustur() {
    if (!$("yr-misafir").value) throw new Error("Önce misafir seçin.");
    if (!$("yr-oda").value) throw new Error("Önce boş oda arayıp bir oda seçin.");
    const r = await apiPost("/api/rezervasyonlar", {
      misafir_id: Number($("yr-misafir").value), oda_id: Number($("yr-oda").value),
      giris_tarihi: $("yr-giris").value, cikis_tarihi: $("yr-cikis").value, kisi_sayisi: Number($("yr-kisi").value) || 1 });
    basari("Rezervasyon oluşturuldu (onaylı), oda " + r.oda_no + ".");
    $("yr-oda").innerHTML = '<option value="">Önce oda arayın</option>';
    await rezervasyonlariYukle();
  }

  // ============ Konaklamalar ============
  let aktifKonaklama = null;
  async function konaklamalariYukle() {
    const kutu = $("kon-liste");
    kutu.innerHTML = '<div class="bos-mesaj">Yükleniyor…</div>';
    try {
      const v = await apiGet("/api/konaklamalar" + sorgu({ durum: $("kn-durum").value, limit: 50 }));
      kutu.innerHTML = tabloYap([
        { baslik: "No", alan: "konaklama_id" },
        { baslik: "Oda", goster: (k) => "<b>" + kacis(k.oda_no) + "</b>" },
        { baslik: "Misafir", goster: (k) => kacis(k.misafir_adi) },
        { baslik: "Giriş", goster: (k) => tarihSaat(k.gercek_giris) },
        { baslik: "Çıkış", goster: (k) => k.gercek_cikis ? tarihSaat(k.gercek_cikis) : '<span class="durum temizlikte">Devam ediyor</span>' },
        { baslik: "", sag: true, goster: (k) => '<button class="btn kucuk ikincil" data-hesap="' + k.konaklama_id + '">Hesap</button>' },
      ], v.konaklamalar, "Kayıt yok.");
    } catch (e) { kutu.innerHTML = '<div class="bos-mesaj">' + kacis(e.message) + "</div>"; }
  }

  let hizmetKatalogu = null;
  async function hesapAc(id) {
    aktifKonaklama = Number(id);
    sekmeAc("konaklamalar");
    const bolum = $("kon-detay-bolum"), kutu = $("kon-detay");
    bolum.classList.remove("gizli");
    kutu.innerHTML = '<div class="bos-mesaj">Yükleniyor…</div>';
    try {
      if (!hizmetKatalogu) hizmetKatalogu = (await apiGet("/api/ek-hizmetler")).hizmetler;
      const [k, h, hz, od] = await Promise.all([
        apiGet("/api/konaklamalar/" + id), apiGet("/api/konaklamalar/" + id + "/hesap"),
        apiGet("/api/konaklamalar/" + id + "/hizmetler"), apiGet("/api/konaklamalar/" + id + "/odemeler")]);
      const acik = !k.gercek_cikis;
      $("kon-detay-baslik").textContent = "Oda " + k.oda_no + " · " + k.misafir_adi + (acik ? "" : " (check-out yapıldı)");
      let ht = '<div class="ozet">' +
        "<div><b>" + para(h.oda_tutari) + "</b><span>Oda tutarı" + (acik ? " (tahmini)" : "") + "</span></div>" +
        "<div><b>" + para(h.hizmet_tutari) + "</b><span>Hizmetler</span></div>" +
        "<div><b>" + para(h.toplam_tutar) + "</b><span>Toplam</span></div>" +
        "<div><b>" + para(h.odenen_tutar) + "</b><span>Ödenen</span></div>" +
        "<div><b>" + para(h.kalan_tutar) + "</b><span>Kalan</span></div></div>";
      if (acik) {
        const secenek = hizmetKatalogu.map((x) => '<option value="' + x.hizmet_id + '">' + kacis(x.hizmet_adi) + " · " + para(x.birim_fiyat) + "</option>").join("");
        ht += '<div class="izgara" style="margin-bottom:1.5rem">' +
          '<div><label>Ek hizmet</label><select id="hz-sec">' + secenek + "</select>" +
          '<div class="satir" style="margin-top:.5rem"><input id="hz-adet" type="number" min="1" max="100" value="1" style="width:5rem">' +
          '<button class="btn kucuk" id="hz-ekle">Hizmet ekle</button></div></div>' +
          '<div><label>Ödeme al</label><div class="satir" style="margin-top:0"><input id="od-tutar" type="number" min="1" step="0.01" placeholder="Tutar" value="' + (Number(h.kalan_tutar) > 0 ? Number(h.kalan_tutar) : "") + '" style="width:8rem">' +
          '<select id="od-tur" style="width:6rem"><option value="nakit">Nakit</option><option value="kart">Kart</option></select>' +
          '<button class="btn kucuk" id="od-ekle">Ödeme ekle</button></div></div>' +
          '<div><label>Check-out</label><div class="satir" style="margin-top:0"><select id="co-tur" style="width:6rem"><option value="nakit">Nakit</option><option value="kart">Kart</option></select>' +
          '<button class="btn kucuk pirinc" id="co-yap">Check-out yap</button></div>' +
          (yoneticiMi() ? '<label style="margin-top:.5rem;font-weight:400"><input type="checkbox" id="co-test" style="width:auto"> Hata ile dene (ROLLBACK gösterimi)</label>' : "") +
          '<div class="not" style="margin:.4rem 0 0">Kalan tutar check-out sırasında tahsil edilir.</div></div></div>';
      }
      ht += "<h3>Hizmetler</h3>" + tabloYap([
        { baslik: "Hizmet", alan: "hizmet_adi" }, { baslik: "Adet", alan: "adet" },
        { baslik: "Birim fiyat", sag: true, goster: (x) => para(x.birim_fiyat) },
        { baslik: "Tutar", sag: true, goster: (x) => para(x.tutar) },
      ], hz.hizmetler, "Ek hizmet yok.") +
      "<h3 style='margin-top:1.4rem'>Ödemeler</h3>" + tabloYap([
        { baslik: "Tarih", goster: (x) => tarihSaat(x.tarih) }, { baslik: "Tür", alan: "odeme_turu" },
        { baslik: "Tutar", sag: true, goster: (x) => para(x.tutar) },
      ], od.odemeler, "Ödeme yok.");
      kutu.innerHTML = ht;
      bolum.scrollIntoView({ behavior: "smooth", block: "start" });

      if (acik) {
        $("hz-ekle").onclick = (e) => kilitle(e.target, async () => {
          await apiPost("/api/konaklamalar/" + id + "/hizmetler", { hizmet_id: Number($("hz-sec").value), adet: Number($("hz-adet").value) || 1 });
          basari("Hizmet eklendi."); await hesapAc(id);
        });
        $("od-ekle").onclick = (e) => kilitle(e.target, async () => {
          await apiPost("/api/konaklamalar/" + id + "/odemeler", { tutar: Number($("od-tutar").value), odeme_turu: $("od-tur").value });
          basari("Ödeme kaydedildi."); await hesapAc(id);
        });
        $("co-yap").onclick = (e) => {
          const test = $("co-test") && $("co-test").checked;
          if (!confirm("Check-out yapılsın mı?\nKalan tutar: " + para(h.kalan_tutar) + (test ? "\n\nHATA TESTİ AÇIK: işlem geri alınacak." : ""))) return;
          kilitle(e.target, async () => {
            try {
              const body = { odeme_turu: $("co-tur").value };
              if (test) body.test_hata = 1;
              const s = await apiPost("/api/konaklamalar/" + id + "/checkout", body);
              basari("Check-out tamamlandı. Tahsil edilen: " + para(s.odenen_tutar));
            } finally { await hesapAc(id); }
          });
        };
      }
    } catch (e) { kutu.innerHTML = '<div class="bos-mesaj">' + kacis(e.message) + "</div>"; }
  }

  // ============ Misafirler ============
  async function misafirleriYukle() {
    const kutu = $("mis-liste");
    kutu.innerHTML = '<div class="bos-mesaj">Yükleniyor…</div>';
    try {
      const v = await apiGet("/api/misafirler" + sorgu({ ara: $("ms-ara").value.trim(), limit: 50 }));
      kutu.innerHTML = tabloYap([
        { baslik: "No", alan: "misafir_id" },
        { baslik: "Ad soyad", goster: (m) => "<b>" + kacis(m.ad + " " + m.soyad) + "</b>" },
        { baslik: "TC / pasaport", alan: "tc_pasaport_no" },
        { baslik: "Telefon", goster: (m) => kacis(m.telefon || "-") },
        { baslik: "E-posta", alan: "eposta" },
        { baslik: "", sag: true, goster: (m) => '<button class="btn kucuk ikincil" data-rezac="' + m.misafir_id + '" data-ad="' + kacis(m.ad + " " + m.soyad) + '">Rezervasyon aç</button>' },
      ], v.misafirler, "Misafir bulunamadı.");
    } catch (e) { kutu.innerHTML = '<div class="bos-mesaj">' + kacis(e.message) + "</div>"; }
  }

  // ============ Temizlik ============
  async function temizlikYukle() {
    const kutu = $("tz-liste");
    kutu.innerHTML = '<div class="bos-mesaj">Yükleniyor…</div>';
    try {
      if (!$("tz-kisi").dataset.dolu) {
        const g = await apiGet("/api/temizlik/gorevliler");
        g.gorevliler.forEach((p) => {
          const o = document.createElement("option"); o.value = p.personel_id; o.textContent = p.ad + " " + p.soyad;
          $("tz-kisi").appendChild(o);
        });
        $("tz-kisi").dataset.dolu = "1";
      }
      const v = await apiGet("/api/temizlik" + sorgu({ durum: $("tz-durum").value, limit: 50 }));
      kutu.innerHTML = tabloYap([
        { baslik: "Oda", goster: (t) => "<b>" + kacis(t.oda_no) + "</b>" },
        { baslik: "Tarih", goster: (t) => tarih(t.tarih) },
        { baslik: "Durum", goster: (t) => durumYazi(t.durum) },
        { baslik: "Yapan", goster: (t) => kacis(t.personel_adi || "-") },
        { baslik: "", sag: true, goster: (t) => t.durum === "bekliyor" ? '<button class="btn kucuk" data-temiz="' + t.temizlik_id + '">Temizlik tamam</button>' : "" },
      ], v.temizlik_kayitlari, "Bekleyen temizlik yok.");
    } catch (e) { kutu.innerHTML = '<div class="bos-mesaj">' + kacis(e.message) + "</div>"; }
  }

  // ============ Kurulum ============
  function kur() {
    sekmeVeBolum("pano", "Oda panosu", "Oda panosu", "Odaların şu anki durumu. Etiketin rengi odanın durumunu gösterir.",
      '<div class="bolum"><div id="pano-icerik"></div></div>');
    sekmeVeBolum("bugun", "Bugün", "Bugün", "Bugün gelecek ve ayrılacak misafirler.",
      '<div class="bolum"><div id="bugun-icerik"></div></div>');
    sekmeVeBolum("rezervasyonlar", "Rezervasyonlar", "Rezervasyonlar",
      "Beklemedeki rezervasyonları onaylayın, onaylı olanlarda check-in yapın.",
      '<div class="bolum"><details id="yr-kutu"><summary style="cursor:pointer;font-weight:600;color:var(--deniz)">Misafir adına yeni rezervasyon</summary>' +
        '<div class="izgara" style="margin-top:1rem">' +
        '<div><label for="yr-ara">Misafir ara (ad, telefon, e-posta, TC)</label><input id="yr-ara"><div class="satir" style="margin-top:.4rem"><button class="btn kucuk ikincil" id="yr-ara-d" type="button">Ara</button></div></div>' +
        '<div><label for="yr-misafir">Misafir</label><select id="yr-misafir"><option value="">Önce misafir arayın</option></select></div>' +
        '<div><label for="yr-giris">Giriş</label><input id="yr-giris" type="date"></div>' +
        '<div><label for="yr-cikis">Çıkış</label><input id="yr-cikis" type="date"></div>' +
        '<div><label for="yr-kisi">Kişi</label><input id="yr-kisi" type="number" min="1" value="1"></div></div>' +
        '<div class="satir"><button class="btn ikincil" id="yr-oda-ara" type="button">Boş odaları ara</button>' +
        '<div style="min-width:280px;flex:1"><label for="yr-oda">Oda</label><select id="yr-oda"><option value="">Önce oda arayın</option></select></div>' +
        '<button class="btn" id="yr-olustur" type="button">Rezervasyonu oluştur</button></div></details></div>' +
      '<div class="bolum"><div class="satir" style="margin-top:0;margin-bottom:1rem">' +
        '<div><label for="rz-durum">Durum</label><select id="rz-durum"><option value="">Tümü</option><option value="beklemede">Beklemede</option><option value="onayli">Onaylı</option><option value="tamamlandi">Tamamlandı</option><option value="iptal">İptal</option></select></div>' +
        '<div><label for="rz-bas">Giriş (başlangıç)</label><input id="rz-bas" type="date"></div>' +
        '<div><label for="rz-bit">Giriş (bitiş)</label><input id="rz-bit" type="date"></div>' +
        '<button class="btn ikincil" id="rz-filtre">Filtrele</button></div>' +
        '<div class="not" id="rez-sayi"></div><div id="rez-liste"></div></div>');
    sekmeVeBolum("konaklamalar", "Konaklamalar", "Konaklamalar",
      "Odada kalan misafirler. Hesap düğmesiyle hizmet ekleyin, ödeme alın ve check-out yapın.",
      '<div class="bolum"><div class="satir" style="margin-top:0;margin-bottom:1rem"><div><label for="kn-durum">Durum</label>' +
        '<select id="kn-durum"><option value="acik">Şu an kalanlar</option><option value="kapali">Check-out yapılmış</option><option value="">Hepsi</option></select></div></div>' +
        '<div id="kon-liste"></div></div>' +
      '<div class="bolum gizli" id="kon-detay-bolum"><h2 id="kon-detay-baslik">Hesap</h2><div id="kon-detay"></div></div>');
    sekmeVeBolum("misafirler", "Misafirler", "Misafirler", "Misafir arayın ya da yeni misafir kaydedin (telefonla gelen veya kayıtsız misafirler için).",
      '<div class="bolum"><div class="satir" style="margin-top:0;margin-bottom:1rem"><div style="flex:1;min-width:240px"><label for="ms-ara">Ara (ad, soyad, e-posta, TC, telefon)</label><input id="ms-ara"></div>' +
        '<button class="btn ikincil" id="ms-ara-d">Ara</button></div><div id="mis-liste"></div></div>' +
      '<div class="bolum"><h2>Yeni misafir</h2><form id="ms-form"><div class="izgara">' +
        '<div><label for="ms-ad">Ad</label><input id="ms-ad" required></div><div><label for="ms-soyad">Soyad</label><input id="ms-soyad" required></div>' +
        '<div><label for="ms-tc">TC kimlik / pasaport no</label><input id="ms-tc" required></div><div><label for="ms-eposta">E-posta</label><input id="ms-eposta" type="email" required></div>' +
        '<div><label for="ms-tel">Telefon</label><input id="ms-tel" placeholder="5xx xxx xx xx"></div><div><label for="ms-dogum">Doğum tarihi</label><input id="ms-dogum" type="date"></div></div>' +
        '<div class="satir"><button class="btn" type="submit" id="ms-kaydet">Misafiri kaydet</button></div></form></div>');
    sekmeVeBolum("temizlik", "Temizlik", "Temizlik", "Check-out sonrası temizlik bekleyen odalar. Tamamlanınca oda tekrar boş olur.",
      '<div class="bolum"><div class="satir" style="margin-top:0;margin-bottom:1rem"><div><label for="tz-durum">Durum</label>' +
        '<select id="tz-durum"><option value="bekliyor">Bekleyenler</option><option value="tamamlandi">Tamamlananlar</option><option value="">Hepsi</option></select></div>' +
        '<div><label for="tz-kisi">Temizliği yapan</label><select id="tz-kisi"><option value="">Belirtilmedi</option></select></div></div>' +
        '<div id="tz-liste"></div></div>');

    // --- Olaylar ---
    $("bugun-icerik").onclick = (e) => {
      const c = e.target.closest("button[data-checkin]"); if (c) return checkInYap(c.dataset.checkin, c);
      const h = e.target.closest("button[data-hesap]"); if (h) hesapAc(h.dataset.hesap);
    };
    $("rez-liste").onclick = (e) => {
      const c = e.target.closest("button[data-checkin]"); if (c) return checkInYap(c.dataset.checkin, c);
      const o = e.target.closest("button[data-onayla]");
      if (o) return kilitle(o, async () => { await apiPost("/api/rezervasyonlar/" + o.dataset.onayla + "/onayla"); basari("Rezervasyon onaylandı."); await rezervasyonlariYukle(); });
      const i = e.target.closest("button[data-iptal]");
      if (i && confirm("Rezervasyon " + i.dataset.iptal + " iptal edilsin mi?"))
        kilitle(i, async () => { await apiPost("/api/rezervasyonlar/" + i.dataset.iptal + "/iptal"); basari("Rezervasyon iptal edildi."); await rezervasyonlariYukle(); });
    };
    $("rz-durum").onchange = rezervasyonlariYukle;
    $("rz-filtre").onclick = rezervasyonlariYukle;
    $("yr-giris").value = bugunISO(0); $("yr-cikis").value = bugunISO(1);
    $("yr-giris").onchange = () => { const g = $("yr-giris").value; if (g && $("yr-cikis").value <= g) $("yr-cikis").value = new Date(new Date(g).getTime() + 86400000).toISOString().slice(0, 10); };
    $("yr-ara-d").onclick = (e) => kilitle(e.target, yrMisafirAra);
    $("yr-oda-ara").onclick = (e) => kilitle(e.target, yrOdaAra);
    $("yr-olustur").onclick = (e) => kilitle(e.target, yrOlustur);
    $("kn-durum").onchange = konaklamalariYukle;
    $("kon-liste").onclick = (e) => { const h = e.target.closest("button[data-hesap]"); if (h) kilitle(h, () => hesapAc(h.dataset.hesap)); };
    $("ms-ara-d").onclick = misafirleriYukle;
    $("ms-ara").onkeydown = (e) => { if (e.key === "Enter") misafirleriYukle(); };
    $("mis-liste").onclick = (e) => {
      const b = e.target.closest("button[data-rezac]"); if (!b) return;
      const s = $("yr-misafir"); s.innerHTML = "";
      const o = document.createElement("option"); o.value = b.dataset.rezac; o.textContent = b.dataset.ad; s.appendChild(o);
      sekmeAc("rezervasyonlar"); $("yr-kutu").open = true;
    };
    $("ms-form").onsubmit = (e) => {
      e.preventDefault();
      kilitle($("ms-kaydet"), async () => {
        const g = { ad: $("ms-ad").value.trim(), soyad: $("ms-soyad").value.trim(), tc_pasaport_no: $("ms-tc").value.trim(), eposta: $("ms-eposta").value.trim() };
        if ($("ms-tel").value.trim()) g.telefon = $("ms-tel").value.trim();
        if ($("ms-dogum").value) g.dogum_tarihi = $("ms-dogum").value;
        await apiPost("/api/misafirler", g);
        basari("Misafir kaydedildi.");
        $("ms-form").reset();
        await misafirleriYukle();
      });
    };
    $("tz-durum").onchange = temizlikYukle;
    $("tz-liste").onclick = (e) => {
      const b = e.target.closest("button[data-temiz]"); if (!b) return;
      kilitle(b, async () => {
        const govde = $("tz-kisi").value ? { personel_id: Number($("tz-kisi").value) } : {};
        await apiPost("/api/temizlik/" + b.dataset.temiz + "/tamamla", govde);
        basari("Temizlik tamamlandı, oda boş.");
        await temizlikYukle();
      });
    };

    document.addEventListener("sekme-acildi", (e) => {
      const ad = e.detail;
      if (ad === "pano") panoYukle();
      if (ad === "bugun") bugunYukle();
      if (ad === "rezervasyonlar") rezervasyonlariYukle();
      if (ad === "konaklamalar") konaklamalariYukle();
      if (ad === "misafirler") misafirleriYukle();
      if (ad === "temizlik") temizlikYukle();
    });
  }
  return { kur: kur };
})();
