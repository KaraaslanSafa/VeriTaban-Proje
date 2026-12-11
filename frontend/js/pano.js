/* Oda panosu: vw_oda_durum görünümünü anahtar etiketleriyle gösterir (resepsiyon ve yönetici). */
(function () {
  const ETIKET = { bos: "Boş", dolu: "Dolu", temizlikte: "Temizlikte", bakimda: "Bakımda" };

  async function panoYukle() {
    const kutu = document.getElementById("pano-icerik");
    kutu.innerHTML = '<div class="bos-mesaj">Odalar yükleniyor…</div>';
    try {
      const v = await apiGet("/api/raporlar/oda-durum");
      const ozet = Object.keys(ETIKET).map((d) =>
        '<div><b>' + (v.durum_ozeti[d] || 0) + "</b><span>" + ETIKET[d] + "</span></div>").join("");
      const kat = {};
      v.odalar.forEach((o) => { (kat[o.kat] = kat[o.kat] || []).push(o); });
      let h = '<div class="ozet">' + ozet + "</div>";
      Object.keys(kat).sort((a, b) => a - b).forEach((k) => {
        h += "<h3 style='margin:1.4rem 0 .8rem'>" + kacis(k) + ". kat</h3><div class='pano'>";
        kat[k].forEach((o) => {
          h += '<div class="anahtar ' + kacis(o.durum) + '" title="' + kacis(o.tip_adi + " - " + ETIKET[o.durum]) + '">' +
               "<b>" + kacis(o.oda_no) + "</b><span>" + kacis(o.tip_adi) + "</span></div>";
        });
        h += "</div>";
      });
      kutu.innerHTML = h;
    } catch (e) {
      kutu.innerHTML = '<div class="bos-mesaj">' + kacis(e.message) + "</div>";
    }
  }
  window.panoYukle = panoYukle;
})();
