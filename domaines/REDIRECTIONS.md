# Redirections et mise en ligne

Inventaire des URL fait le 2026-12-16 à partir des sitemaps Wix et de la Wayback Machine. Aucune des deux propriétés n'est dans la Search Console de V pour Design : à faire ajouter pour vérifier qu'aucune autre URL ne reçoit de clics.

## 1. Redirections 301 déjà dans `vercel.json`

### lusineacademiedebarbier.com

| Ancienne URL (Wix) | Nouvelle URL | Note |
|---|---|---|
| `/` | `/` | Conservée |
| `/inscription` | `/inscription` | Conservée |
| `/les-témoignages` (et `/les-t%C3%A9moignages`, `/les-temoignages`) | `/formateurs` | Provisoire. Quand les 3 vidéos témoignages arrivent, créer `/temoignages` et y pointer cette redirection |
| `/index.html` | `/` | Filet |
| `lusineacademiedebarbier.com/*` (sans www) | `https://www.lusineacademiedebarbier.com/*` | Règle d'hôte |
| `http://…` | `https://…` | Automatique chez Vercel |

### mathieucourtemanche.com

| Ancienne URL (Wix) | Nouvelle URL | Note |
|---|---|---|
| `/` | `/` | Conservée, ancres `#formateur`, `#formations`, `#notorit`, `#formulaire` gardées |
| `/copie-de` | `https://www.lusineacademiedebarbier.com/formation-barbier-coiffeur` | Ancienne page « cours de barbier » (coupe, rasage, médias sociaux) |
| `/copie-de-copie-de` | `https://www.lusineacademiedebarbier.com/formation-barbier-coiffeur` | Doublon de la précédente |
| `/e-v-e-n-e-m-e-n-t-s` | `/#notorit` | Page vide sur Wix |
| `/index.html` | `/` | Filet |
| `mathieucourtemanche.com/*` (sans www) | `https://www.mathieucourtemanche.com/*` | Règle d'hôte |

## 2. Redirections ailleurs : à trancher avec Mathieu

La soumission #1347 et `plan-seo-consolidation.md` prévoyaient l'inverse : envoyer ces deux domaines vers lesbarbares.ca. Avec deux sites autonomes, garder aussi les pages Académie et Mathieu sur lesbarbares.ca crée deux pages par sujet qui se font concurrence dans Google. Option recommandée ci-dessous, à confirmer avant de toucher à Shopify. L'autre option : garder ces pages sur lesbarbares.ca en version courte, avec une balise canonique vers le nouveau domaine.


| Où | De | Vers | Pourquoi |
|---|---|---|---|
| Shopify lesbarbares.ca (Navigation › Redirections d'URL) | `/pages/lusineacademie` (et `/lusineacademie`) | `https://www.lusineacademiedebarbier.com/` | La maquette consolidée avait sa propre page Académie : deux pages sur le même sujet se cannibaliseraient |
| Shopify lesbarbares.ca | `/pages/mathieucourtemanche` (et `/mathieucourtemanche`) | `https://www.mathieucourtemanche.com/` | Même raison |
| Thème lesbarbares.ca | Menu « Académie » et « Mathieu Courtemanche » | Liens vers les nouveaux domaines | Fait couler l'autorité du salon vers les deux sites |
| ClickFunnels barbierenligne.com | Bouton « cours en présentiel » s'il existe | `https://www.lusineacademiedebarbier.com/` | |


## 3. Liens hors site à mettre à jour (pas des redirections)

| Où | Lien actuel | Nouveau lien |
|---|---|---|
| Ancien site Wix L'Usine, bouton « cours en ligne » | `barbierenligne.com/cart1588959215739` | Déjà remplacé par `https://www.barbierenligne.com/` |
| Facebook L'Usine (facebook.com/lusineacademie), section À propos | à vérifier | `https://www.lusineacademiedebarbier.com/` |
| Facebook Mathieu Courtemanche formateur barbier, boutons de services | anciens liens Wix | `https://www.lusineacademiedebarbier.com/inscription` |
| Instagram @mathcourtemanche, lien de la bio | à vérifier | `https://www.mathieucourtemanche.com/` |
| Fiches Google des 4 salons | champ « site web » ou lien de produit formation | `https://www.lusineacademiedebarbier.com/` |
| Pubs Meta qui pointent vers les sites Wix | URL de destination | Nouvelles URL + UTM |

## 4. Bascule DNS, dans l'ordre

1. Créer 2 projets Vercel (racine = chaque dossier de `domaines/`), ajouter les variables d'environnement, déployer.
2. Faire valider par Mathieu la page `/confidentialite` (personne responsable, délai de réponse, conservation) : c'est une version de départ.
3. Tester sur l'URL `*.vercel.app` : envoyer un formulaire réel et vérifier le contact dans HighLevel et le courriel de Mathieu.
4. Dans Vercel › Domains : ajouter `www.` comme domaine principal et le domaine nu en redirection vers `www.`.
5. Chez le registraire (les domaines sont gérés par Wix ou ailleurs : à confirmer), pointer `www` en CNAME vers `cname.vercel-dns.com` et le domaine nu en A vers `76.76.21.21`. Si les domaines sont achetés chez Wix, il faut d'abord les transférer ou changer les serveurs DNS.
6. Tester chaque ancienne URL de la section 1 (code 308 ou 301, puis 200).
7. Search Console : ajouter les deux propriétés (domaine), soumettre `/sitemap.xml`, demander l'indexation des pages principales.
8. Garder le forfait Wix 30 jours le temps de valider, puis l'annuler. Ne jamais laisser expirer les domaines.
