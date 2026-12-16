// Vercel Function : reçoit les formulaires du site, crée ou met à jour le contact dans HighLevel (GHL)
// et envoie un avis par courriel (Resend). Aucun secret dans le code : tout passe par les variables d'environnement.
//
// Variables (Vercel > Settings > Environment Variables) :
//   GHL_TOKEN        jeton d'intégration privée HighLevel (portée contacts.write)
//   GHL_LOCATION_ID  id du sous-compte Les Barbares
//   SITE_TAG         étiquette ajoutée au contact, ex. « site-lusineacademie » ou « site-mathieucourtemanche »
//   RESEND_API_KEY   clé Resend (facultatif, pour l'avis par courriel)
//   LEAD_FROM        expéditeur vérifié dans Resend, ex. « L'Usine <formulaires@lusineacademiedebarbier.com> »
//   LEAD_TO          destinataire de l'avis, ex. « mathieu@lesbarbares.ca »

const GHL = 'https://services.leadconnectorhq.com';
const MAX = { prenom: 80, nom: 120, courriel: 200, telephone: 40, programme: 120, lieu: 80, horaire: 80, message: 3000, page: 300, formulaire: 60 };

function clean(v, n) { return String(v == null ? '' : v).replace(/[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, n || 200); }
function parseBody(req) {
  if (req.body && typeof req.body === 'object') return req.body;
  if (typeof req.body === 'string') return Object.fromEntries(new URLSearchParams(req.body));
  return {};
}
function reply(req, res, status, data) {
  const wantsJson = (req.headers.accept || '').includes('application/json');
  if (wantsJson) return res.status(status).json(data);
  if (data.ok) { res.statusCode = 303; res.setHeader('Location', '/merci'); return res.end(); }
  res.statusCode = 303; res.setHeader('Location', (data.back || '/') + '?erreur=1'); return res.end();
}

export default async function handler(req, res) {
  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); return res.status(405).end(); }
  const b = parseBody(req);

  // Anti-robot : champ piège rempli, ou formulaire rempli en moins de 3 secondes (durée mesurée dans le navigateur)
  if (clean(b.site_web)) return reply(req, res, 200, { ok: true, redirect: '/merci' });
  if (b.t !== undefined && b.t !== '' && Number(b.t) < 3000) return reply(req, res, 200, { ok: true, redirect: '/merci' });

  const f = {};
  for (const k of Object.keys(MAX)) f[k] = clean(b[k], MAX[k]);
  if (!f.prenom && !f.nom && b.nom) f.nom = clean(b.nom, 120);
  // Le formulaire de Mathieu n'a qu'un champ « nom » complet : on le découpe
  if (!f.prenom && f.nom.includes(' ')) { const p = f.nom.split(/\s+/); f.prenom = p.shift(); f.nom = p.join(' '); }
  const marketing = b.consentement_marketing === 'oui';
  let back = (f.page || '/').split('?')[0];
  if (!/^\/(?![\/\\])/.test(back)) back = '/';

  const emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.courriel);
  const phoneDigits = f.telephone.replace(/\D/g, '');
  if (!(f.prenom || f.nom) || !emailOk || (f.telephone && phoneDigits.length < 10)) {
    return reply(req, res, 422, { ok: false, back, error: 'Vérifiez votre nom, votre courriel et votre téléphone (10 chiffres).' });
  }

  const tags = [process.env.SITE_TAG || 'site-formulaire', 'formation-presentiel', 'form-' + (f.formulaire || 'contact')];
  if (/intensive|coiffeu/i.test(f.programme)) tags.push('prog-journee-intensive');
  else if (/compl/i.test(f.programme)) tags.push('prog-formation-complete');
  else if (/ligne/i.test(f.programme)) tags.push('prog-en-ligne');
  if (marketing) tags.push('consentement-marketing');

  const resume = [
    `Formulaire : ${f.formulaire} (${req.headers.host || ''}${f.page})`,
    `Nom : ${[f.prenom, f.nom].filter(Boolean).join(' ')}`,
    `Courriel : ${f.courriel}`, `Téléphone : ${f.telephone || 'non fourni'}`,
    f.programme && `Programme : ${f.programme}`, f.lieu && `Lieu : ${f.lieu}`, f.horaire && `Horaire : ${f.horaire}`,
    `Consentement marketing : ${marketing ? 'oui' : 'non'}`, '', f.message || '(aucun message)',
  ].filter(x => x !== false && x !== '').join('\n');

  let saved = false, mailed = false;

  if (process.env.GHL_TOKEN && process.env.GHL_LOCATION_ID) {
    const h = { Authorization: `Bearer ${process.env.GHL_TOKEN}`, Version: '2021-07-28', 'Content-Type': 'application/json', Accept: 'application/json' };
    try {
      const r = await fetch(`${GHL}/contacts/upsert`, { method: 'POST', headers: h, body: JSON.stringify({
        locationId: process.env.GHL_LOCATION_ID, firstName: f.prenom, lastName: f.nom, email: f.courriel,
        phone: phoneDigits ? '+1' + phoneDigits.slice(-10) : undefined, source: req.headers.host || 'site web' }) });
      const d = await r.json().catch(() => ({}));
      const id = d && d.contact && d.contact.id;
      if (r.ok && id) {
        saved = true;
        await Promise.allSettled([
          fetch(`${GHL}/contacts/${id}/tags`, { method: 'POST', headers: h, body: JSON.stringify({ tags }) }),
          fetch(`${GHL}/contacts/${id}/notes`, { method: 'POST', headers: h, body: JSON.stringify({ body: resume }) }),
        ]);
      } else console.error('GHL upsert', r.status, JSON.stringify(d).slice(0, 300));
    } catch (e) { console.error('GHL', e.message); }
  }

  if (process.env.RESEND_API_KEY && process.env.LEAD_TO && process.env.LEAD_FROM) {
    try {
      const r = await fetch('https://api.resend.com/emails', { method: 'POST',
        headers: { Authorization: `Bearer ${process.env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ from: process.env.LEAD_FROM, to: process.env.LEAD_TO.split(','), reply_to: f.courriel,
          subject: `Nouvelle demande : ${[f.prenom, f.nom].join(' ').trim()}${f.programme ? ' · ' + f.programme : ''}`, text: resume }) });
      mailed = r.ok;
      if (!r.ok) console.error('Resend', r.status, (await r.text()).slice(0, 300));
    } catch (e) { console.error('Resend', e.message); }
  }

  if (!saved && !mailed) {
    return reply(req, res, 502, { ok: false, back, error: "L'envoi n'a pas fonctionné. Appelez-nous au 514 898-0758 ou écrivez à mathieu@lesbarbares.ca." });
  }
  return reply(req, res, 200, { ok: true, redirect: '/merci' });
}
