# Sites autonomes : lusineacademiedebarbier.com et mathieucourtemanche.com

Recréés le 2026-12-16 au design system de lesbarbares.ca (`../DESIGN.md`, même `site.css`). Remplacent les deux sites Wix. Hébergement prévu : Vercel, un projet par dossier.

- Générer : `python3 scripts/build_domaines.py` (depuis la racine BARBARES). Ne pas éditer les `.html` à la main.
- Tester en local : `python3 scripts/serve_domaines.py domaines/lusineacademiedebarbier.com 3460` (ou `mathieucourtemanche.com 3461`). URL propres, redirections et formulaire simulé.

## Pages

| Site | URL | Rôle |
|---|---|---|
| L'Usine | `/` | Accueil : 2 parcours, méthode, fondateur, lieux, médias, FAQ |
| L'Usine | `/formation-barbier` | Formation complète, 17 semaines, aucune expérience |
| L'Usine | `/formation-barbier-coiffeur` | Journée intensive coiffeuse et coiffeur, 430 $ |
| L'Usine | `/formateurs` | L'équipe de formation |
| L'Usine | `/inscription` | Formulaire (URL Wix conservée) |
| Mathieu | `/` | Profil, parcours, formations, médias, entreprises, FAQ, formulaire (`#formulaire`) |
| Les deux | `/confidentialite`, `/merci` (noindex), `/404` | Loi 25, page de conversion, erreur |

Les ancres de l'ancien site Mathieu sont conservées : `#formateur`, `#formations`, `#notorit`, `#formulaire`. Sur L'Usine : `#informations` (inscription).

## Formulaires : Vercel Function + HighLevel

Vercel n'a pas de produit de formulaires intégré (c'est Netlify Forms qui fait ça). Le plus solide ici : une fonction `api/lead.js` dans chaque site.

1. Le formulaire est un vrai `<form method="post" action="/api/lead">` : il marche même sans JavaScript.
2. La fonction valide les champs côté serveur, filtre les robots (champ piège invisible + envoi en moins de 3 secondes), sans CAPTCHA.
3. Elle crée ou met à jour le contact dans **HighLevel** (le CRM où sont déjà les 542 leads formation), ajoute les étiquettes (`site-lusineacademie`, `prog-journee-intensive`, `consentement-marketing`…) et une note avec la demande complète.
4. Elle envoie un avis par courriel à Mathieu via **Resend** (facultatif, en double sécurité).
5. Le visiteur arrive sur `/merci`, l'URL de conversion pour Meta et Google Ads. Un événement `generate_lead` part aussi dans `dataLayer`.

Variables d'environnement à créer dans chaque projet Vercel :

| Variable | Valeur |
|---|---|
| `GHL_TOKEN` | Jeton d'intégration privée HighLevel (Settings › Private Integrations, portée contacts.write) |
| `GHL_LOCATION_ID` | Id du sous-compte Les Barbares |
| `SITE_TAG` | `site-lusineacademie` ou `site-mathieucourtemanche` |
| `RESEND_API_KEY` | Clé Resend (facultatif) |
| `LEAD_FROM` | Expéditeur vérifié dans Resend, ex. `L'Usine <formulaires@lusineacademiedebarbier.com>` |
| `LEAD_TO` | `mathieu@lesbarbares.ca` |

Si ni HighLevel ni Resend ne répondent, le visiteur voit un message d'erreur avec le téléphone, jamais une fausse confirmation. Dans HighLevel, un workflow « Contact Tag added = site-lusineacademie » peut ensuite envoyer le texto de confirmation et l'avis interne.

## Redirections

Voir `REDIRECTIONS.md`.
