const $ = (id) => document.getElementById(id);
chrome.storage.local.get(['adres', 'anahtar', 'pasif'], (v) => {
  $('pasif').checked = v.pasif === true;
  $('adres').value = v.adres || 'http://127.0.0.1:7798';
  $('anahtar').value = v.anahtar || '';
});
$('kaydet').addEventListener('click', () => {
  chrome.storage.local.set({ adres: $('adres').value.trim(), anahtar: $('anahtar').value.trim(), pasif: $('pasif').checked }, () => {
    $('durum').textContent = 'Kaydedildi';
  });
});
