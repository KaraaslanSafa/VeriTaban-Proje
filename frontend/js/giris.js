/* Giriş ve misafir kayıt sayfası */
(function () {
  // Zaten giriş yapılmışsa rolüne uygun sayfaya git
  const mevcut = Oturum.kullanici();
  if (Oturum.jeton() && mevcut && ROL_SAYFASI[mevcut.rol]) { location.href = ROL_SAYFASI[mevcut.rol]; return; }

  const $ = (id) => document.getElementById(id);
  const hataKutusu = $("hata");
  function hataYaz(m) { hataKutusu.textContent = m; hataKutusu.classList.toggle("gizli", !m); }

  function sekmeSec(giris) {
    $("sek-giris").classList.toggle("aktif", giris);
    $("sek-kayit").classList.toggle("aktif", !giris);
    $("form-giris").classList.toggle("gizli", !giris);
    $("form-kayit").classList.toggle("gizli", giris);
    hataYaz("");
  }
  $("sek-giris").onclick = () => sekmeSec(true);
  $("sek-kayit").onclick = () => sekmeSec(false);

  async function girisYap(eposta, parola) {
    const s = await apiPost("/api/auth/login", { kullanici_adi: eposta, parola: parola });
    Oturum.kaydet(s.access_token, s.kullanici);
    location.href = ROL_SAYFASI[s.kullanici.rol];
  }

  $("form-giris").onsubmit = async (e) => {
    e.preventDefault();
    hataYaz("");
    const dugme = e.target.querySelector("button");
    dugme.disabled = true;
    try { await girisYap($("g-eposta").value.trim(), $("g-parola").value); }
    catch (x) { hataYaz(x.message); }
    finally { dugme.disabled = false; }
  };

  // ---- Kayıt: 1) bilgileri gir, e-postaya kod gelsin  2) kodu gir, kayıt tamamlansın ----
  const alanlar = ["k-ad", "k-soyad", "k-tc", "k-eposta", "k-tel", "k-dogum", "k-parola"];
  let kodAdimi = false;
  let sayac = null;

  function kayitGovdesi() {
    const govde = {
      ad: $("k-ad").value.trim(), soyad: $("k-soyad").value.trim(),
      tc_pasaport_no: $("k-tc").value.trim(), eposta: $("k-eposta").value.trim(),
      parola: $("k-parola").value,
    };
    if ($("k-tel").value.trim()) govde.telefon = $("k-tel").value.trim();
    if ($("k-dogum").value) govde.dogum_tarihi = $("k-dogum").value;
    return govde;
  }
  function adimiAyarla(kodVar) {
    kodAdimi = kodVar;
    alanlar.forEach((id) => { $(id).readOnly = kodVar; });
    $("kod-alan").classList.toggle("gizli", !kodVar);
    $("kayit-dugme").textContent = kodVar ? "Kaydı tamamla" : "Doğrulama kodu gönder";
    if (kodVar) { $("k-kod").value = ""; $("k-kod").focus(); } else if (sayac) { clearInterval(sayac); sayac = null; }
  }
  function beklemeBaslat(sn) {
    const d = $("kod-tekrar");
    if (sayac) clearInterval(sayac);
    d.disabled = true;
    let kalan = sn;
    const yaz = () => { d.textContent = kalan > 0 ? "Kodu tekrar gönder (" + kalan + " sn)" : "Kodu tekrar gönder"; };
    yaz();
    sayac = setInterval(() => {
      kalan -= 1; yaz();
      if (kalan <= 0) { clearInterval(sayac); sayac = null; d.disabled = false; }
    }, 1000);
  }
  async function kodIste() {
    const s = await apiPost("/api/auth/kayit-kodu", kayitGovdesi());
    $("kod-bilgi").textContent = s.mesaj + " Kod " + s.gecerlilik_dakika + " dakika geçerli. Gelmediyse spam klasörüne bakın.";
    adimiAyarla(true);
    beklemeBaslat(s.yeniden_gonder_saniye);
  }

  $("kod-duzenle").onclick = () => { hataYaz(""); adimiAyarla(false); };
  $("kod-tekrar").onclick = async () => {
    hataYaz("");
    const d = $("kod-tekrar");
    d.disabled = true;
    try { await kodIste(); } catch (x) { hataYaz(x.message); d.disabled = false; }
  };

  $("form-kayit").onsubmit = async (e) => {
    e.preventDefault();
    hataYaz("");
    const dugme = $("kayit-dugme");
    dugme.disabled = true;
    try {
      if (!kodAdimi) {
        await kodIste();
      } else {
        const govde = kayitGovdesi();
        govde.kod = $("k-kod").value.trim();
        await apiPost("/api/auth/kayit", govde);
        await girisYap(govde.eposta, govde.parola); // kayıttan sonra otomatik giriş
      }
    } catch (x) { hataYaz(x.message); }
    finally { dugme.disabled = false; }
  };
})();
