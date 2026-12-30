/* Mensaje del recibo al cliente y registro de "enviado" (lo usan caja.html y recibo.html) */
window.RBRecibo = (() => {
  const SB = 'https://pumdulcvvnxsdagnysur.supabase.co', K = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB1bWR1bGN2dm54c2RhZ255c3VyIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTUyNTY3NDYsImV4cCI6MjExMDgzMjc0Nn0.uL6KZifTwgOy1nc7VBvgjyiyXjFqWJZIsfWUPKR-wcQ';
  const dia = () => new Date().toLocaleDateString('en-CA', {timeZone: 'America/Panama'});
  const RESENA = '2026-12-29'; /* solo ese día: mensaje con el link de reseñas de Google */
  const GARANTIA = '⚠️ *GARANTÍA: 3 DÍAS HÁBILES*\nTiene 3 días hábiles para revisar que la pieza esté bien y le quede a su auto. *Pasado ese plazo no hay devolución.*';
  function mensaje(L, link){
    if (dia() === RESENA) return '¡Gracias por tu compra en *Rastro Búnker*! 🔧🚗\n\nAquí te dejamos tu recibo 👇' + (link ? '\n' + link : '') + '\n\n' + L + '\n\n⚠️ *GARANTÍA: 3 DÍAS HÁBILES*\nTienes 3 días hábiles para revisar que la pieza esté bien y le quede a tu auto. *Pasado ese plazo no hay devolución.*\n\n⭐ ¿Nos ayudas contando en Google cómo te fue? Toma menos de un minuto:\nhttps://g.page/r/CfEQi1f8EwPdEBM/review\n\nCualquier cosa que necesites, escríbenos por aquí. 🙌';
    return 'Hola 👋 Le saluda *Rastro Búnker*. Gracias por su compra.\n\n🧾 *Este es el recibo de su pieza*\n' + L + (link ? '\n\nVea su recibo aquí 👇\n' + link : '') + '\n\n' + GARANTIA;
  }
  async function huella(t){ const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)); return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join(''); }
  async function anotar(nom){
    try {
      const h = await huella(nom);
      const r = await fetch(SB + '/rest/v1/recibos_enviados', {method: 'POST', keepalive: true, headers: {apikey: K, Authorization: 'Bearer ' + K, 'Content-Type': 'application/json', Prefer: 'return=minimal'}, body: JSON.stringify({h})});
      return r.ok || r.status === 409;
    } catch(e) { return false; }
  }
  return {mensaje, huella, anotar};
})();
