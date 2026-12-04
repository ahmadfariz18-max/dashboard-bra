"""
Bangun halaman statis dashboard (GitHub Pages) dari file web app Apps Script.

Sumber: ../bra-dashboard-webapp/Index.html, Gaya.html, Aplikasi.html (tidak diubah).
Hasil : index.html di folder ini. Jalankan ulang setiap kali file web app berubah, lalu commit + push.

Bedanya dengan halaman di script.google.com: google.script.run diganti penghubung (fetch POST ke doPost web app)
tanpa cookie akun Google, sehingga browser yang login ke banyak akun Google tidak dibelokkan ke /u/N/.
"""
import os
import re

SINI = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(SINI, '..', 'bra-dashboard-webapp')
API_URL = 'https://script.google.com/macros/s/AKfycbydwtDICjcyt7vbVabJBuqiyWbTMTRpHKcSg61SZa5ZCqzMNlwa82K4-ISztN2j6SAx/exec'


def baca(nama):
    return open(os.path.join(WEB, nama), encoding='utf-8').read().replace('\r', '')


kode = baca('Kode.gs')
versi = re.search(r"const VERSI = '([^']+)'", kode).group(1)

PENGHUBUNG = """<script>
  // Penghubung ke Apps Script: meniru google.script.run / url / history di halaman luar Google.
  (function () {
    var API_URL = '%s';
    function panggil(fn, args) {
      return fetch(API_URL, { method: 'POST', credentials: 'omit', redirect: 'follow',
        headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify({ fn: fn, args: args }) })
        .then(function (r) { if (!r.ok) throw new Error('Server dashboard tidak menjawab (' + r.status + '). Coba lagi.'); return r.json(); })
        .then(function (j) { if (!j.ok) throw new Error(j.error || 'Terjadi kesalahan.'); return j.data; });
    }
    function buatRun(ok, gagal) {
      return new Proxy({}, { get: function (_, nama) {
        if (nama === 'withSuccessHandler') return function (f) { return buatRun(f, gagal); };
        if (nama === 'withFailureHandler') return function (f) { return buatRun(ok, f); };
        return function () {
          var args = [].slice.call(arguments);
          panggil(String(nama), args)
            .then(function (d) { if (ok) ok(d); })
            .catch(function (e) {
              var err = e instanceof Error ? e : new Error(String(e));
              if (/Failed to fetch|NetworkError|Load failed/i.test(err.message)) err = new Error('Koneksi ke server dashboard gagal. Periksa internet lalu coba lagi.');
              if (gagal) gagal(err); else console.error(err);
            });
        };
      } });
    }
    window.google = { script: {
      run: buatRun(null, null),
      url: { getLocation: function (cb) {
        var p = {}; new URLSearchParams(location.search).forEach(function (v, k) { p[k] = v; });
        var hasil = { hash: location.hash.replace(/^#/, ''), parameter: p };
        setTimeout(function () { cb(hasil); }, 0);   // async seperti aslinya: tunggu semua skrip halaman selesai dimuat
      } },
      history: { replace: function (state, params, hash) {
        var q = new URLSearchParams(); Object.keys(params || {}).forEach(function (k) { if (params[k]) q.set(k, params[k]); });
        history.replaceState(null, '', location.pathname + (q.toString() ? '?' + q.toString() : '') + (hash ? '#' + hash : ''));
      } }
    } };
  })();
</script>
""" % API_URL

idx = baca('Index.html')
idx = idx.replace("<?!= include_('Gaya'); ?>", baca('Gaya.html'))
idx = idx.replace("<?= versi ?>", versi)
idx = idx.replace("<script>var AWAL = <?!= awalJson ?>;</script>", "<script>var AWAL = null;</script>")
idx = idx.replace("<?!= include_('Aplikasi'); ?>", PENGHUBUNG + baca('Aplikasi.html'))
idx = idx.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n  <title>Dashboard Aftersales BRA</title>\n'
                  '  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
                  '  <meta name="robots" content="noindex, nofollow">\n'
                  '  <link rel="icon" href="https://www.gstatic.com/images/branding/product/1x/sheets_2020q4_48dp.png">')
sisa = re.findall(r'<\?.*?\?>', idx)
assert not sisa, sisa
open(os.path.join(SINI, 'index.html'), 'w', encoding='utf-8', newline='\n').write(idx)
print('index.html dibangun, versi', versi, len(idx), 'byte')
