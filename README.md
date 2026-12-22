# Rafaël Digneaux · Mathématiques

[Site](https://rdigneaux.github.io/) · [Suivre la publication](https://github.com/rdigneaux/rdigneaux.github.io/actions) · [Historique](https://github.com/rdigneaux/rdigneaux.github.io/commits/main/)

## Première publication

Dans [Settings → Pages](https://github.com/rdigneaux/rdigneaux.github.io/settings/pages), sélectionner **GitHub Actions** comme source. Pour relancer manuellement, ouvrir [Publication du site](https://github.com/rdigneaux/rdigneaux.github.io/actions/workflows/site.yml), puis **Run workflow** sur `main`.

## Corriger une page depuis GitHub

Ouvrir un lien ci-dessous, modifier le texte, puis cliquer sur **Commit changes** et confirmer sur `main`. Les fichiers et leur historique sont publics. Ne jamais y déposer de données privées.

GitHub Actions reconstruit les pages et les PDF. En cas d’échec de compilation, la version en ligne reste intacte. Consulter le journal de publication avant de corriger le fichier.

- [Accueil](https://github.com/rdigneaux/rdigneaux.github.io/edit/main/pages/about.qmd)
- [Coordonnées](https://github.com/rdigneaux/rdigneaux.github.io/edit/main/donnees/contact.yml)
- [Recherche](https://github.com/rdigneaux/rdigneaux.github.io/edit/main/pages/research.qmd)
- [Publications](https://github.com/rdigneaux/rdigneaux.github.io/edit/main/donnees/publications.yml)
- [CV](https://github.com/rdigneaux/rdigneaux.github.io/edit/main/donnees/cv.yml)
- [Travaux en cours et compléments du CV](https://github.com/rdigneaux/rdigneaux.github.io/edit/main/donnees/complement-cv.yml)
- [Enseignement](https://github.com/rdigneaux/rdigneaux.github.io/edit/main/donnees/teaching.yml)
- [Exposés](https://github.com/rdigneaux/rdigneaux.github.io/edit/main/donnees/talks.yml)
- [Conférences](https://github.com/rdigneaux/rdigneaux.github.io/edit/main/donnees/conferences.yml)
- [Agrégation et recasage](https://github.com/rdigneaux/rdigneaux.github.io/edit/main/agregation/agregation.qmd)
- [Exemple de développement · Fermat](https://github.com/rdigneaux/rdigneaux.github.io/edit/main/agregation/fermat.qmd)
- [Sommaire des khôlles](https://github.com/rdigneaux/rdigneaux.github.io/edit/main/kholles/kholles.qmd)
- [Oraux blancs](https://github.com/rdigneaux/rdigneaux.github.io/edit/main/pages/oraux-blancs.qmd)
- [Conseils aux concours](https://github.com/rdigneaux/rdigneaux.github.io/edit/main/pages/ecrits.qmd)
- [Miscellanées](https://github.com/rdigneaux/rdigneaux.github.io/edit/main/pages/miscellanees.qmd)

[Tous les développements](agregation/) · [Tous les chapitres de khôlles](kholles/)

## Modifier mon site en local

Enregistrer les fichiers en UTF-8. Depuis le dossier qui contient ce guide, lancer `quarto render`, puis ouvrir `dist/index.html`. Le rendu met à jour la date affichée, les sommaires et les PDF concernés. Il ne publie rien sur Internet.

## Où écrire ?

| Contenu | Fichier |
|---|---|
| Accueil, coordonnées | pages/about.qmd et donnees/contact.yml |
| Recherche | pages/research.qmd |
| Publications | donnees/publications.yml |
| CV | donnees/cv.yml |
| Exposés et conférences | donnees/talks.yml et donnees/conferences.yml |
| Enseignement | donnees/teaching.yml |
| Miscellanées | pages/miscellanees.qmd |
| Conseils aux concours | pages/ecrits.qmd |

Le blog reste vide. Son message d’attente se trouve dans pages/blog.qmd.

## CV et enseignement

Copier un bloc à l’endroit voulu. Garder deux espaces devant chaque ligne après la première. Utiliser des guillemets si le texte contient un deux-points suivi d’une espace.

```yaml
- annee: 2025–26
  fr: Probabilités discrètes
  en: Discrete probability
  lieu: L2 · Université de Lille
```

Pour un intitulé commun aux deux langues, remplacer les deux lignes fr et en par une seule ligne titre.

## Exposés

```yaml
- annee: 2026–27
  titre: Rigidity of long-range Gibbs point processes
  evenement: GeoSto26
  lieu: Rouen
  duree: 30 min
  lien: https://geosto26.sciencesconf.org/
```

L’année universitaire la plus récente apparaît en premier. À année égale, ajouter si besoin une ligne `date: 2026-10-15` au format année-mois-jour. Les exposés datés précèdent les autres, qui gardent leur ordre de saisie. Le lien et la durée sont facultatifs. Pour une conférence suivie, conserver seulement evenement, lieu et éventuellement lien.

## Publications

Placer la plus récente en tête. Elle apparaîtra aussi sur l’accueil.

```yaml
- titre: Mon article
  arxiv: '2510.17257'
  fr: Avec mes coauteurs. À paraître dans
  en: With my coauthors. Forthcoming in
  revue: Nom de la revue
```

Remplacer le numéro d’exemple par celui de l’article. Sans arXiv, utiliser les champs lien et pdf avec des URL complètes. Pour une référence BibTeX, reprendre le bloc bibtex existant en conservant son indentation. Pour le résumé, créer pages/_resume-mon-article.qmd sur le modèle de pages/_resume-transport.qmd et ajouter `resume: _resume-mon-article` à l’entrée.

## Texte bilingue et maths

```markdown
::: {lang="fr"}
Un *mot* et une formule $x^2$.
:::

::: {lang="en"}
A *word* and a formula $x^2$.
:::
```

## Agrégation

Créer un fichier comme agregation/mon-sujet.qmd avec un nom unique en minuscules sans accents, chiffres et tirets autorisés. Prendre exemple sur fermat.qmd.

```markdown
# Mon sujet

::: {.theoreme}
**Théorème.** *Énoncé.*
:::

*Preuve.* Démonstration. [□]{.qed}
```

Le titre rejoint automatiquement les compléments. Pour le classer en algèbre ou en analyse, ajouter la ligne `- mon-sujet` à la position voulue dans donnees/algebre.yml ou donnees/analyse.yml. Chaque identifiant ne doit apparaître que dans une liste. Pour le recasage, saisir `[Mon sujet](#mon-sujet)` dans les cases concernées du tableau de agregation/agregation.qmd. Les numéros du sommaire sont calculés à partir de ce tableau.

## Khôlles

Dans un chapitre de kholles/, ajouter par exemple

```markdown
## Espaces euclidiens

### 12. Projection orthogonale

Soit $E$ un espace euclidien…
```

Garder les numéros existants pour préserver les liens. Pour un nouveau chapitre, ajouter aussi son lien dans kholles/kholles.qmd comme les autres chapitres.

## Installation et rendu

Installer Python 3.9 ou plus récent avec PyYAML (sous Ubuntu, paquet python3-yaml), Quarto et, pour les PDF, pdfLaTeX avec Latin Modern, geometry, amsmath, amssymb, graphicx et xcolor. Les PDF sont générés au premier rendu. Le fichier empreintes.json permet de ne recompiler que les fiches nouvelles ou modifiées. Pour tout réimprimer, lancer `python3 imprimer.py` puis `quarto render`.

Avec Pandoc 3 seul à la place de Quarto, utiliser `python3 rendu.py`. Pour prévisualiser le résultat, lancer `python3 -m http.server 8000 -d dist` et ouvrir http://localhost:8000.


## CV bilingue

La page CV propose le PDF correspondant à la langue choisie. Les deux fichiers sont recalculés lors du rendu si leur contenu change. Pour les générer seuls, lancer `python3 cv.py` (pdfLaTeX avec Latin Modern, geometry, hyperref et xcolor).

- Dans donnees/cv.yml, ajouter `section: recherche` pour une expérience de recherche. Sans ce champ, la ligne va dans Formation.
- Les enseignements, publications, exposés et conférences proviennent des mêmes listes que le site. Pour une conférence, indiquer aussi annee, par exemple `annee: 2026–27`.
- Ajouter `cv: false` à une entrée pour la retirer des PDF. Avec `web: false`, elle reste dans les PDF mais disparaît de la page web. Ces options ne rendent pas les données confidentielles.
- Les travaux en cours, volumes horaires, activités, langues et outils se trouvent dans donnees/complement-cv.yml. Le lien du site et le courriel sont dans donnees/contact.yml.
- Après un ajout important, vérifier la pagination. Le modèle cv.tex impose un saut de page avant les enseignements.

Pour garder une chronologie courte sur le site, mettre web: false sur les entrées réservées au PDF. Les champs periode, court_fr, court_en, sous_fr et sous_en personnalisent uniquement la période, le titre et le sous-titre visibles sur le site.
Pour le partage de liens, adapter url_site dans donnees/contact.yml au domaine de déploiement.

## Adresses des pages

Le rendu crée un dossier avec index.html pour chaque page. Les rubriques académiques utilisent /research/, /talks/, /teaching/ et /cv/. Le nom du fichier fermat.qmd détermine l’adresse /agregation/fermat/. Même principe pour /kholles/reduction/. Garder ces noms pour préserver les liens. Les liens internes en Markdown comme [Fermat](#fermat) sont convertis automatiquement. Les anciens favoris en # restent pris en charge à l’accueil.
