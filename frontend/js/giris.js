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

  $("form-kayit").onsubmit = async (e) => {
    e.preventDefault();
    hataYaz("");
    const dugme = e.target.querySelector("button");
    dugme.disabled = true;
    const govde = {
      ad: $("k-ad").value.trim(), soyad: $("k-soyad").value.trim(),
      tc_pasaport_no: $("k-tc").value.trim(), eposta: $("k-eposta").value.trim(),
      parola: $("k-parola").value,
    };
    if ($("k-tel").value.trim()) govde.telefon = $("k-tel").value.trim();
    if ($("k-dogum").value) govde.dogum_tarihi = $("k-dogum").value;
    try {
      await apiPost("/api/auth/kayit", govde);
      await girisYap(govde.eposta, govde.parola); // kayıttan sonra otomatik giriş
    } catch (x) { hataYaz(x.message); }
    finally { dugme.disabled = false; }
  };
})();
