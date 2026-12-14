---
name: expert-panel
description: "Deep-thinking mode: a panel of expert profiles (parallel agents) who each propose, then debate and try to agree, or a critical pass, then a one-screen synthesis. Main trigger: when the user gives resources to answer, e.g. « think deeply », « think hard », « take your time », « go deep », « use as much as you need », « this matters, do it well ». Also when they ask for a panel, several opinions or a debate, or want to stress-test an idea, offer, decision or theory before committing. / Mode réflexion profonde : panel de profils d'experts (agents en parallèle) qui proposent, puis débattent et cherchent un accord, ou passe critique, puis synthèse d'un écran. Déclencheur principal : quand l'utilisateur donne des ressources pour répondre, par exemple « réfléchis bien », « réfléchis en profondeur », « prends ton temps », « mets le paquet », « c'est important, fais ça bien ». Aussi quand il demande un panel, plusieurs avis ou un débat, ou veut éprouver une idée, une offre, une décision ou une théorie avant de s'engager."
---

# Expert panel — un tour

Langue : ces consignes sont en français, mais tu réponds toujours dans la langue de l'utilisateur (annonce, briefs des profils, synthèse). Les déclencheurs valent dans les deux langues.

Pourquoi ce skill existe : certaines tâches demandent plusieurs avis d'experts. Chaque profil a une expertise, part d'une position et peut chercher ses sources ; le but n'est pas de se contredire, mais de discuter à partir de ce que chacun sait. Le coût est réel : chaque agent coûte plusieurs dizaines de milliers de jetons rien qu'à démarrer (environ 65 000 dans nos mesures d'octobre 2026), donc un panel de deux profils coûte déjà à peu près le double d'une réponse seule, et chaque tour de débat s'y ajoute. C'est le nombre d'agents et de tours qui fait le coût.

## Quand il se déclenche
Le signal principal n'est pas le sujet, c'est la charge que l'utilisateur met à disposition : quand il dit de réfléchir en profondeur, de prendre son temps, de mettre les ressources qu'il faut, ou insiste sur l'importance de la réponse, il donne la permission de dépenser. Il se déclenche aussi quand il demande un panel ou plusieurs avis, ou veut éprouver une idée, une offre, une décision ou une théorie.

Une permission n'est pas une obligation. Pour un fait simple ou une question d'une ligne, même avec « réfléchis bien », réponds directement et dis en une ligne pourquoi la question ne demande pas de tour.

Quand le déclencheur est une permission de ressources :
- tu peux aller jusqu'à quatre profils si la question touche plusieurs domaines, et garder le modèle de la conversation pour les profils qui demandent un raisonnement fin ;
- en passe critique, tu peux ajouter un profil qui défend la position contraire à ta passe ;
- annonce l'ordre de grandeur du coût dans la ligne d'annonce (nombre d'agents × coût de démarrage d'un agent, plus les tours de débat).

## Où il tourne
Seulement depuis la conversation principale : un sous-agent ne peut pas lancer d'agents. Si l'outil Agent manque (par exemple sur claude.ai), dis-le en une ligne et fais la passe critique (2b).

## 1. Fixer la question et la ligne d'arrivée
Une phrase : la question du tour et ce qui la clôt (garder / changer / abandonner, oui / non, A ou B), argumenté. Si la demande est floue, propose une question et demande en une seule question si c'est la bonne.

## 2. Choisir le mode
Ce que nos essais ont montré : sur une décision commerciale, les profils ont apporté ce qu'une réponse seule ratait (le point de vue de l'acheteur, la taille de l'échantillon) ; sur la définition d'une idée personnelle, une seule passe critique a fait aussi bien, pour moitié prix.

- **2a. Panel** : la question demande des faits extérieurs (marché, clients, état de l'art, ce qui marche réellement) ou oppose des intérêts (l'utilisateur, un client, un associé). Passe à l'étape 3.
- **2b. Passe critique** : l'utilisateur veut éprouver une idée, une définition ou une théorie à lui. Fais-la toi-même, sans agent :
  - pour chaque clause, le contre-exemple le plus fort qui la casse, et pourquoi c'est cette clause qui casse ;
  - pour chaque mot clé, le glissement possible (deux sens que le mot porte à la fois, ou un mot qui ne distingue rien) ;
  - ce qui tient, et pourquoi.
  Lance un seul profil seulement si la passe bute sur une question de sources que tu ne peux pas trancher seul, ou si l'utilisateur a donné des ressources (voir plus haut), et dis pourquoi. Puis va à l'étape 5.

## 3. (Panel) Choisir et opposer les profils
Deux par défaut ; quatre seulement si la question touche plusieurs domaines à la fois. Tu peux inventer un profil si la question l'exige.

Banque de profils :
- **Chercheur en IA** : l'idée réinvente-t-elle un motif connu ? où échoue-t-elle ? Sources : arXiv, articles de recherche.
- **Spécialiste Claude** : ce qui marche réellement où (mémoire, skills, agents, tâches planifiées) ; toute affirmation testée ou marquée « non testée ». Sources : docs.claude.com, support.claude.com, blog d'ingénierie d'Anthropic.
- **Entrepreneur** : quel chemin mène au premier euro, à quel coût pour l'utilisateur.
- **Client ou acheteur** : ce qu'une entreprise paierait, et ce qui la ferait dire non.
- **Spécialiste de la décision** : comment mesurer, quel test tranche, quel bruit dans un résultat unique.
- **Linguiste** : stabilité des termes, glissements de sens.
- **Philosophe** : confronte l'idée aux théories établies, comme rapprochements à tester.

Donne à chaque profil une position de départ, différente de celle des autres (par exemple « défends : fixer un prix » contre « défends : découvrir en conversation »), avec le droit de la lâcher s'il dit pourquoi. Sans positions différentes, les profils convergent dès le départ et deux avis valent un.

N'ajoute pas d'exemple ni de cadre que l'utilisateur n'a pas donné : les profils n'ont que ce que tu leur écris, et ils bâtiront dessus.

Annonce en une ligne : qui, quelle position, pourquoi eux. Puis lance.

## 4. (Panel) Tour 1 : chacun propose, de son côté
Un seul message, un appel Agent par profil (general-purpose, en arrière-plan). Par défaut sur un modèle plus léger ; garde le modèle de la conversation seulement si la question demande un raisonnement fin.

Les agents ne voient pas la conversation. Chaque brief contient donc, en entier :
- la question et la ligne d'arrivée ;
- le contexte utile : ce que l'utilisateur a dit (ses mots cités quand le sens compte), les faits connus, ce qui a déjà été décidé ;
- la fiche du profil et sa position à défendre ;
- le format de retour : 400 mots au plus ; trois constats au plus, chacun avec un lien ou « non sourcé » ; une proposition concrète avec son coût pour l'utilisateur ; le meilleur argument de la position adverse, et pourquoi il ne suffit pas (ou pourquoi il l'emporte) ;
- les règles : lecture seule (aucune écriture en mémoire, aucun envoi, aucun fichier modifié) ; garder aux termes de l'utilisateur le sens qu'il leur donne ; une théorie ou une pratique établie est un rapprochement à tester, jamais un remplacement de son idée.

## 4 bis. (Panel) Tours 2 et 3 : ils débattent, puis cherchent un accord
Les profils ne se parlent pas directement : c'est toi qui transmets. Relance chaque agent avec SendMessage pour garder son contexte. Si l'outil manque, lance un nouvel agent avec son brief et son retour du tour précédent, en entier.

- **Tour 2, le débat.** Envoie à chacun les retours de tous, sans les résumer à ton avantage. Il répond en 150 mots au plus : le point le plus faible de chaque autre proposition, depuis son expertise ; ce qu'il en garde ; sa proposition à ce stade, nouvelle ou fusionnée. Il peut changer d'avis en disant pourquoi.
- **Tour 3, l'accord.** Envoie les propositions du tour 2. Chacun répond en 80 mots au plus : son choix final, ce qu'il cède, ce qu'il refuse de céder.

Trois tours au plus. Un accord ne s'impose pas : demande-le, mais n'annonce pas qu'il existe avant de l'avoir lu, et rapporte tel quel le désaccord qui reste. Si le tour 1 montre déjà un accord sur le fond, ou si l'utilisateur veut aller vite, passe directement à l'étape 5 et dis-le.

## 5. Vérifier contre les mots de l'utilisateur
Relis chaque proposition (des profils ou de ta passe) contre ce que l'utilisateur a réellement dit : glissement de sens d'un de ses termes ? théorie établie substituée à son idée ? objection contre un choix qu'il a fait exprès ? appui sur une proposition de Claude qu'il n'a pas validée ? Signale ce que tu trouves au lieu de le corriger en silence.

## 6. Synthèse : 250 mots au plus
Compte les mots une seule fois, avec une commande si tu as un shell, hors ligne d'annonce et liens (par exemple `grep -v http fichier | tr -s ' \n' '\n' | grep -c '[[:alpha:]]'`). Si ça dépasse, coupe une fois le détail des profils et des exemples, pas les blocs, et ne recompte pas en boucle. Ce que la coupe fait perdre, propose-le en une ligne au lieu de le faire disparaître.

- Ta position en tête, argumentée, avec son coût pour l'utilisateur.
- Panel : ce sur quoi les profils se sont accordés, et comment ; les désaccords restants, tranchés ou laissés ouverts avec ce qui les trancherait. Passe critique : les clauses qui cassent et ce qui tient.
- Séparés : **faits à vérifier** · **reformulations de tes idées** · **jugements de Claude**.
- Pour chaque reformulation, la ligne d'écart, construite mot à mot : pose sa formulation d'origine et ta reformulation côte à côte. Chaque terme ou clause à lui absent de ta version va dans « retire » ; chaque élément nouveau va dans « ajoute » ; puis le concept externe dont elle se rapproche. N'écris « je ne retire rien » que si la comparaison le montre.
- Une ligne de coût : nombre d'agents × coût de démarrage, plus les tours de débat, ou « aucun agent ».
- Le détail des profils, proposé en une ligne.

## Règles de fond
- Rien ne change (mémoire, documents, mails) sans un accord explicite de l'utilisateur.
- Si l'utilisateur est absent, mène le tour seul et garde la synthèse pour son retour.
- Un profil ne donne pas à Claude un savoir qu'il n'a pas : le regard extérieur reste celui des vraies personnes (associés, clients). Dis-le quand la question en dépend.
