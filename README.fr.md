# Seventh Moon LoRA Studio

Bibliothèque visuelle et nodes de pile LoRA pour ComfyUI. Importez les aperçus Civitai, ajoutez vos propres images et retrouvez vos LoRA par modèle de base ou par catégorie. Chaque fiche peut aussi conserver ses prompts et ses images de référence.

**Nouveautés de la 0.5.8** · Recherche plus rapide dans les grandes collections, chargement des piles allégé et menu **Backups** dédié. Exportez depuis la barre latérale, **Expand** ou **+ Add LoRA**. Restaurez depuis la bibliothèque.

**[Télécharger le ZIP 0.5.8](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/download/v0.5.8/SeventhMoon-LoRA-Studio.zip)** · [Nouveautés de la 0.5.8](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/tag/v0.5.8) · [English documentation](README.md)

## Installation

Dans une installation ComfyUI classique, ouvrir un terminal à la racine de ComfyUI en utilisant son environnement Python.

```cmd
git clone https://github.com/marcmalade/SeventhMoon-LoRA-Studio.git custom_nodes/SeventhMoon-LoRA-Studio
python -m pip install -r custom_nodes/SeventhMoon-LoRA-Studio/requirements.txt
```

- **ZIP**. Télécharger la dernière version ci-dessus et extraire le dossier `SeventhMoon-LoRA-Studio` dans `ComfyUI/custom_nodes/`. Vérifier que `__init__.py` est à la racine du dossier du node, puis exécuter la commande `pip install` ci-dessus avec le Python de ComfyUI (3.11 ou plus récent).
- **Windows Portable**. Depuis la racine `ComfyUI_windows_portable`, après la copie ou le clonage dans `ComfyUI/custom_nodes/`, exécuter `python_embeded\python.exe -m pip install -r ComfyUI\custom_nodes\SeventhMoon-LoRA-Studio\requirements.txt`.
- **ComfyUI Manager**. Si l’installation par URL Git est disponible, utiliser l’adresse du dépôt, puis redémarrer ComfyUI. [Guide officiel d’installation](https://docs.comfy.org/installation/install_custom_node)

Redémarrer ComfyUI. Le node accepte les versions de Pillow et d’aiohttp utilisées par ComfyUI, y compris quand d’autres extensions ont besoin de Pillow 12. Avant Pillow 13, les aperçus affichent dans le navigateur les fichiers déjà stockés. À partir de Pillow 13, LoRA Studio peut produire des miniatures plus légères sur le serveur. Le catalogue, les fiches privées, les prompts et les nodes sont utilisables sans compte ni clé API.

Pour mettre à jour une installation Git, lancer `git pull --ff-only` dans le dossier du node. Pour une installation ZIP, remplacer ce dossier par celui du dernier ZIP. Réinstaller les dépendances et redémarrer ComfyUI. La bibliothèque est stockée dans le dossier utilisateur de ComfyUI.

## Brancher le node dans un workflow

| Node | Branchement |
| --- | --- |
| **SML Power LoRA (Model Only)** | Relier `MODEL` entre le chargeur de modèle et le sampler ou le guider. |
| **SML Power LoRA (Model and CLIP)** | Relier `MODEL` et `CLIP`. Brancher la sortie `CLIP` sur le node d’encodage de texte. |

Dans le menu du graphe, chercher **SML Power LoRA** ou ouvrir la catégorie **Seventh Moon Labs**. Le node applique les LoRA sans exiger de prompt. La sortie `STRING` peut rester débranchée et ne renvoie que les trigger words cochés explicitement.

1. Ouvrir **Add LoRA**, puis cliquer sur la ligne ou la tuile. Sa force recommandée est copiée dans la ligne si elle existe. La valeur initiale est `1` pour une fiche sans force enregistrée. Les flèches des champs **MODEL** et **CLIP** ajustent chaque force par pas de `0,05`.
2. Modifier la **force** directement dans la ligne. La variante Model and CLIP possède des valeurs `MODEL` et `CLIP` indépendantes. Mettre une force à `0` pour ignorer cette branche. Dans `ⓘ`, **Apply to stack** recopie la force recommandée sur la branche modèle.
3. La corbeille d’une ligne retire le LoRA du stack. Dans **… → Set category**, laisser le champ vide place la ligne sans catégorie. **Use library category** reprend celle de la fiche. **Stack options → Group by category** affiche des groupes repliables en conservant l’ordre d’application et les forces.
4. Enregistrer les piles dans **Stack options → Presets**. Le workflow conserve sa propre pile, ses catégories et l’état des groupes repliés. Un clic hors d’un menu le ferme.

## Bibliothèque et fiches

- Ouvrir **SML LoRA Library** dans la barre latérale. Le catalogue utilise les chemins et les extensions enregistrés par ComfyUI pour `loras`, sous-dossiers compris. **Rescan files** actualise la présence des fichiers. En cas de collision de chemin relatif entre deux racines, ComfyUI choisit le fichier de la première racine correspondante.
- Dans la barre latérale, **+** ou un clic sur la ligne envoie le LoRA au seul loader du graphe, même s’il est désélectionné. Si plusieurs loaders sont présents, Studio privilégie celui qui est sélectionné ou le dernier utilisé, puis demande de choisir si nécessaire. **Expand** et le sélecteur proposent **List** et des tuiles verticales **Tiles**. Le titre et **See** ouvrent la fiche modifiable.
- **Group by…** groupe les fiches par modèle de base, par catégorie, ou par les deux dans l’ordre choisi. **Add LoRAs** ouvre une sélection multiple avec recherche instantanée. **Unassigned → Assign LoRAs** permet d’affecter plusieurs fiches sans catégorie à une catégorie existante ou nouvelle.
- Le menu **Categories** de la bibliothèque et du sélecteur permet de rechercher puis de cocher les catégories à afficher. **Artistic**, **Characters**, **NSFW** et **Styles** sont proposées par défaut. Ce filtre se combine avec le filtre de modèles de base.
- Le bouton **Category** d’un LoRA et le menu **Categories** de sa fiche permettent de lui affecter plusieurs catégories. Dans chaque menu, **+ New Category** se trouve en dernière ligne. Dans la bibliothèque, le **×** à côté d’une catégorie permet de la supprimer après confirmation. Chaque LoRA conserve ses autres catégories et passe dans **Unassigned** s’il n’en reste aucune.
- **Filters → Hidden categories** masque les catégories cochées par défaut dans la bibliothèque, le sélecteur et les résultats de recherche. Le réglage est enregistré dans ce navigateur. **Show hidden categories** les révèle dans la vue en cours.
- Si la recherche ne donne aucun résultat, **Clear search and filters** efface la recherche et les filtres actifs. Les catégories masquées restent masquées.
- **Filters → Base models** propose le catalogue public Civitai et les noms de modèles locaux. Saisir `kr` limite aussitôt la liste aux options Krea et Kroma. Le navigateur mémorise les modèles cochés pour la bibliothèque et le sélecteur.
- Le menu de tri près du nombre de résultats classe les LoRAs par nom affiché, taille ou date de modification du fichier, dans les deux sens. Choisir **File date · newest first** pour voir les fichiers récemment modifiés en haut. Le navigateur mémorise ce choix pour la bibliothèque et le sélecteur. **Tools → Rescan files** met à jour les métadonnées des fichiers immédiatement.

Cliquer en dehors d’une fenêtre de Studio ou sur sa **×** la ferme.
- Dans **Prompts**, écrire ou coller un **Default prompt** et éventuellement un **Default negative prompt**, y compris pour un LoRA privé. Le formulaire enregistre automatiquement les modifications. **Save now** permet de lancer l’écriture immédiatement ou de réessayer après une erreur. Les actions de copie de la fiche permettent de réutiliser ces prompts.
- Dans une fiche, ajouter ou déposer des PNG, JPEG et WebP. La visionneuse conserve les proportions. Utiliser `←` et `→` pour naviguer, `+` et `−` pour zoomer, `0` pour revenir à l’ajustement et `Échap` pour quitter le plein écran ou fermer la fiche. Au zoom, faire glisser l’image pour la déplacer. Le ruban accepte la molette et le trackpad.
- Les commandes de galerie permettent de déplacer une image, lui donner une légende, la choisir comme couverture, remplacer une image personnelle ou la retirer. La copie locale originale reste disponible en pleine définition pendant la consultation.
- **Prompt & settings** présente les données de génération fournies par Civitai quand elles sont disponibles. Pour n’importe quelle image d’exemple, écris ou colle tes propres valeurs, puis utilise **Copy prompt** ou **Use as default** pour le transférer dans la fiche. Les prompts négatifs ont les mêmes commandes. L’éditeur d’image enregistre automatiquement les saisies et propose **Save now**. Les données locales et les métadonnées récupérées sont incluses dans la sauvegarde ZIP.
- Chaque trigger a sa propre zone de texte, retours à la ligne compris. Cliquer sur son libellé le copie. **Copy selected** copie les triggers cochés. Quand la fiche est ouverte depuis un node, ces cases déterminent aussi sa sortie `STRING`.
- Une fiche conserve son identifiant lors d’un renommage reconnu par le système de fichiers. Si un déplacement change son identité, ouvrir la fiche signalée absente et utiliser **Relink missing file**. La fiche de destination doit être non renseignée pour éviter de fusionner deux fiches personnelles par inadvertance.

## Compatibilité

Les deux variantes utilisent le chargement LoRA natif de ComfyUI. Choisir un LoRA compatible avec le modèle ou l’encodeur relié. Pour un format ou un adaptateur qui exige un chargeur dédié, utiliser ce chargeur dans le workflow. Si aucun poids ne correspond aux entrées actives, SML indique le nom du fichier. [Chargeurs LoRA natifs](https://docs.comfy.org/built-in-nodes/LoraLoader)

Ouvrir dans ComfyUI les workflows enregistrés avec les anciens nodes propres à un modèle, puis les réenregistrer. Leurs nodes sont convertis en **SML Power LoRA (Model Only)** en gardant leurs connexions et les réglages de leur pile. Pour les anciens payloads API envoyés directement à ComfyUI, réexporter le workflow mis à jour ou remplacer le `class_type` de l’ancien node par `SMLPowerLoRA`.

Le widget s’appuie sur `addDOMWidget` et l’entrée de workflow reste un `STRING`. Sur un frontend où le widget DOM est indisponible, le champ JSON natif reste visible et les fiches sont accessibles depuis la bibliothèque. [Extensions JavaScript ComfyUI](https://docs.comfy.org/custom-nodes/js/javascript_overview) · [Barre latérale ComfyUI](https://docs.comfy.org/custom-nodes/js/javascript_sidebar_tabs)

## Civitai

L’ouverture de la bibliothèque, du sélecteur ou d’une fiche déclenche en arrière-plan une recherche par SHA-256 sur Civitai. Les fiches marquées explicitement **Private** sont ignorées. Un fichier inchangé sans résultat peut être recherché à nouveau après sept jours. Décochez **Auto Civitai lookup** dans **Tools** pour désactiver la recherche automatique. Le menu **Civitai** d’une fiche permet aussi d’associer une URL ou un identifiant de version.

La galerie affiche jusqu’à 15 exemples. La couverture, les ajouts personnels et les exemples dont les réglages ou la légende ont été modifiés passent en priorité. Les anciens exemples restent dans les exports. Les miniatures sont mises en cache pendant la synchronisation. **Load full size** télécharge l’original de l’image sélectionnée. Pour une fiche déjà liée, **Civitai → Refresh** récupère les vidéos disponibles. Le bouton **Play video** charge les clips MP4 et WebM dans le lecteur intégré. **Download examples for offline use** met les exemples distants affichés en cache. Le serveur traite les pages que Civitai expose avec les permissions du compte et de la région. Pour authentifier les requêtes API, définir la variable `SML_CIVITAI_API_TOKEN` dans l’environnement qui démarre ComfyUI. [API publique Civitai](https://github.com/civitai/civitai-developer-docs/blob/main/site/reference/index.md) · [Pagination et permissions des exemples](https://github.com/civitai/civitai/blob/main/src/pages/api/v1/images/index.ts)

## Sauvegarde et migration

Les données se trouvent dans `seventh-moon-lora-studio` sous le répertoire utilisateur ComfyUI, par défaut `ComfyUI\user\`. La base SQLite distingue les valeurs personnelles des métadonnées Civitai. Les copies d’images sont stockées séparément dans `media`. Chaque import d’image valide le format réel et autorise jusqu’à 48 Mio et 64 mégapixels.

Toute personne ayant accès à l’instance ComfyUI peut consulter ce catalogue partagé. Pour un accès à distance, protège ComfyUI par une passerelle authentifiée ou utilise un réseau privé.

Dans **SML LoRA Library → Backups**, **Export ZIP** sauvegarde les fiches, les exemples déjà mis en cache, leur ordre, les couvertures et les presets. L’export s’arrête si un exemple personnel visible a perdu son original. **Export JSON** sauvegarde les métadonnées et les références. **Import backup** fusionne les fiches en préservant les modifications locales et signale les originaux manquants dans les anciens ZIP. Les poids sont à copier séparément vers les chemins `loras` de la nouvelle installation. Studio demande confirmation avant d’écraser un preset enregistré depuis un node.

## API locale

Les routes sont accessibles sous `/api/sml-lora` dans ComfyUI. Les mutations exigent l’en-tête `X-SML-Studio: 1`. Le flux d’import des images et des archives reçoit directement les octets du fichier. Les autres corps de mutation sont des objets JSON.

| Méthode et route | Fonction |
| --- | --- |
| `GET /catalog`, `POST /scan` | Lire ou rescanner le catalogue. Ajouter `?view=library` pour la liste allégée ou `?view=stack` pour les libellés des nodes. |
| `GET /lookup?file=…`, `GET /cards/{id}` | Retrouver une fiche |
| `PATCH /cards/{id}`, `POST /cards/{id}/relink` | Modifier les champs ou relier un fichier |
| `GET /cards/{id}/media?offset=…&limit=…` | Consulter jusqu’à 15 exemples de la galerie |
| `POST /cards/{id}/media[?replace=…]` | Importer ou remplacer une image |
| `PATCH /cards/{id}/media/{id}` | Actions `cover`, `remove`, `caption`, `move`, `generation` |
| `GET /cards/{id}/media/{id}/generation` | Lire les prompts et réglages associés à une image |
| `GET /images/{id}/original`, `GET /images/{id}/thumbnail` | Lire une image, une vidéo ou une miniature en cache |
| `POST /cards/{id}/media/{id}/download` | Mettre en cache une image Civitai en HD |
| `POST /cards/{id}/civitai` | Démarrer `url`, `hash`, `refresh` ou `offline` |
| `GET` / `DELETE /jobs/{id}` | Suivre ou annuler une opération Civitai |
| `GET` / `POST` / `DELETE /presets` | Lire, enregistrer ou supprimer un preset |
| `GET` / `POST /backup/{json\|zip}` | Exporter ou importer une sauvegarde |

## Installation sur une autre instance ComfyUI

Installer l’extension et ses dépendances dans l’environnement Python de l’autre instance. Placer les poids dans ses chemins `loras` avec les mêmes noms relatifs et la même casse. Le workflow transporte les chemins, les forces, l’ordre et les triggers sélectionnés. Pour transférer aussi les fiches et les médias, utiliser l’export ZIP puis l’import sur la nouvelle instance.

## Licence et références

Le code et la documentation sont distribués sous licence MIT. Le logo Seventh Moon Labs est un élément de marque et reste la propriété de Seventh Moon Labs. [Licence](LICENSE)

L’interface de rgthree a servi de référence fonctionnelle. Seventh Moon LoRA Studio utilise son propre code et ses propres routes. Les maquettes et les images de test ne font pas partie de l’extension. [rgthree Power LoRA Loader](https://github.com/rgthree/rgthree-comfy/blob/main/src_web/comfyui/power_lora_loader.ts) · [Licence rgthree](https://github.com/rgthree/rgthree-comfy/blob/main/LICENSE)
