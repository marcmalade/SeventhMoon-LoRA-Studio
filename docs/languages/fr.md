# Seventh Moon LoRA Studio

**Teste tes derniers LoRAs, réorganise ta pile et garde le résultat.** Seventh Moon LoRA Studio ajoute à ComfyUI une bibliothèque visuelle, des fiches modifiables et deux chargeurs. **File date · newest first** place les téléchargements récents en haut de la liste.

**0.5.8** · La recherche est plus rapide et les piles consomment moins de mémoire. Avec **Backups**, tu peux aussi exporter depuis **+ Add LoRA** et restaurer depuis la bibliothèque.

<p align="center">
  <img src="../media/v058-node.png" width="439" alt="Le node SML Power LoRA avec deux LoRA et des commandes MODEL et CLIP indépendantes.">
</p>

<p align="center">
  <a href="#studio-installation">Installation</a> · <a href="#studio-newest">Tester les derniers téléchargements</a> · <a href="#studio-stack">Créer et réorganiser une pile</a> · <a href="#studio-presets">Sauvegarder et réutiliser une pile</a> · <a href="#studio-options">Toutes les options</a> · <a href="#studio-inspiration">Inspiration</a>
</p>
<p align="center">
  <a href="../../README.md">English</a> · <a href="de.md">Deutsch</a> · <a href="zh-CN.md">简体中文</a> · <a href="ja.md">日本語</a> · <a href="ru.md">Русский</a> · <a href="es.md">Español</a>
</p>

---

<a name="studio-installation"></a>

## Installation

1. Dans **ComfyUI Manager**, cherche **Seventh Moon LoRA Studio** ou `seventh-moon-lora-studio` et installe le pack.
2. Redémarre ComfyUI. Ouvre **SML LoRA Library** dans la barre latérale ou cherche **SML Power LoRA** dans la catégorie **Seventh Moon Labs**.

Pour installer directement la dernière version, utilise le ZIP de la release. Le guide couvre aussi Git et Windows Portable. [ZIP de la dernière version](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/latest/download/SeventhMoon-LoRA-Studio.zip) · [Comfy Registry](https://registry.comfy.org/publishers/seventh-moon-labs/nodes/seventh-moon-lora-studio) · [Guide utilisateur en anglais](../guide.md#installation)

---

<a name="studio-newest"></a>

## Tester les derniers téléchargements

1. Place le fichier dans l’un des dossiers `loras` configurés dans ComfyUI.
2. Ouvre **SML LoRA Library** ou **+ Add LoRA**, puis choisis **File date · newest first**. Tu accèdes aux fichiers récents sans chercher leur nom ni faire défiler la collection. Si un fichier n’apparaît pas, lance **Tools → Rescan files**.
3. Clique sur une ligne ou une tuile pour ajouter le LoRA au loader. Le **+** de la bibliothèque latérale fonctionne aussi quand le loader est désélectionné. Le titre et **See** ouvrent la fiche.

La liste remonte en haut après un changement de tri et affiche la date de modification de chaque fichier. Le navigateur mémorise ce choix pour la bibliothèque et le sélecteur. Si une copie conserve une ancienne date de modification, c’est cette date qui sert au tri.

<p align="center">
  <img src="../media/v058-library.png" width="782" alt="Bibliothèque triée par date, pile de deux LoRA et menus de ligne et de pile.">
</p>

Si la recherche ne donne rien, **Clear search and filters** réinitialise les filtres sans révéler les catégories masquées.

Les tuiles verticales affichent les aperçus entiers, à leurs proportions d’origine. Pour masquer des catégories par défaut dans la bibliothèque et le sélecteur, ouvre **Filters → Hidden categories** et enregistre ta sélection. **Show hidden categories** les révèle dans la vue en cours. Un clic en dehors d’une fenêtre de Studio la ferme, tout comme la **×**.

<details>
<summary><strong>Les 11 modes de tri</strong></summary>

<div align="justify">

<p align="justify">Choisis la date du fichier pour retrouver un téléchargement, la date de la fiche pour reprendre une modification, ou la taille pour repérer les adaptateurs les plus lourds.</p>

- **Name · A–Z** et **Name · Z–A** classent les noms affichés dans les deux sens.
- **File size · largest first** et **File size · smallest first** classent les fichiers par taille.
- **File date · newest first** et **File date · oldest first** classent les dates de modification dans les deux sens.
- **Card updates · newest first** remonte les fiches modifiées ou synchronisées récemment.
- **Base model · A–Z / Z–A** · **Category · A–Z / Z–A** — Trie aussi par modèle de base ou par catégorie, dans les deux sens.

</div>

</details>

---

<a name="studio-stack"></a>

## Créer et réorganiser une pile

- **SML Power LoRA (Model Only)** s’insère sur la branche `MODEL` entre le chargeur et le sampler ou le guider. Chaque LoRA a une force.
- **SML Power LoRA (Model and CLIP)** reçoit `MODEL` et `CLIP`. Relie sa sortie `CLIP` au node d’encodage du texte. Les deux forces sont indépendantes pour chaque LoRA.

**Change l’ordre sans retoucher les forces.** Dans le menu **…** d’une ligne, choisis **Move up** ou **Move down**. La ligne change de place dans l’ordre d’application en conservant ses forces **MODEL** et **CLIP**, son activation, sa catégorie et les triggers cochés.

Crée des groupes repliables avec **Stack options → Group by category** et retrouve la liste dans l’ordre d’application avec **Show application order**. Le regroupement agit sur l’affichage.

### En action

Clique sur **+** ou sur la ligne dans la bibliothèque latérale. La démo montre l’ajout, puis zoome sur le node pour régler les forces, déplacer les LoRA et enregistrer et recharger un preset.

<p align="center">
  <a href="../media/library-to-stack.mp4"><img src="../media/library-to-stack-preview.gif" width="600" alt="Ajout de DC Sci-Fi Grunge avec le bouton plus de la barre latérale, puis gros plan sur les commandes de la pile."></a>
</p>

[Voir la démo complète en MP4](../media/library-to-stack.mp4) · [Crédits de la démo](#studio-credits)

<details>
<summary><strong>Commandes de la pile et triggers</strong></summary>

<div align="justify">

<p align="justify">Teste une pile entière ou un seul adaptateur et choisis les triggers à transmettre au workflow.</p>

- **Enabled** et les cases de ligne activent ou désactivent la pile entière ou un LoRA en gardant les réglages.
- **+ Add LoRA** ajoute un adaptateur. Clique sur le nom d’une ligne pour le remplacer avec ses propres valeurs de départ, tout en gardant l’état activé ou désactivé.
- La **force** commence à la valeur recommandée ou à `1`. Les décimales et valeurs négatives sont acceptées. `0` ignore la branche concernée. **ⓘ → Apply to stack** réapplique la force recommandée sur la branche modèle.
- Dans **ⓘ**, coche les termes de la sortie **Selected triggers**. Elle regroupe les termes sélectionnés des lignes actives. Clique sur un terme pour le copier ou sur **Copy selected** pour copier la sélection.
- La corbeille sur chaque ligne retire le LoRA du stack. Dans **… → Set category**, laisse le champ vide pour retirer la catégorie de la ligne ou clique sur **Use library category** pour reprendre celle de la fiche. **Expand all groups** et **Collapse all groups** agissent sur tous les groupes.

</div>

</details>

---

Ouvre **See** pour examiner un exemple. Dans **Prompt & settings**, choisis **Copy prompt** pour un essai ou **Use as default** pour garder le prompt sur la fiche.

<p align="center">
  <img src="../media/v058-card.png" width="860" alt="Fiche de DC Weirdcore Arthouse Folklore Fantasy avec trigger, tags et exemple de dkpc69.">
</p>

---

<a name="studio-presets"></a>

## Sauvegarder et réutiliser une pile

1. **Enregistre une combinaison.** Dans **Stack options → Presets → Save current stack**, donne un nom à la pile. Le preset garde les LoRAs, l’ordre, les forces, les activations, les triggers et le regroupement. Studio demande confirmation avant d’écraser un preset du même nom.
2. **Réutilise-la dans un autre workflow.** Sur la même instance ComfyUI, ouvre **Presets** sur un autre node SML et choisis le nom enregistré. Cela remplace la pile courante de ce node. Le bouton **×** supprime le preset.
3. **Transfère-la vers une autre installation.** Choisis **SML LoRA Library → Backups → Export ZIP**, puis **Import backup** à destination. **Export JSON** transporte aussi les presets et les références. Installe les fichiers de poids sous les mêmes chemins relatifs dans `loras`. En cas de doublon de nom, le preset de destination est conservé.

<p align="center">
  <img src="../media/v058-presets.png" width="450" alt="Enregistrer la pile ou charger Grunge + Weirdcore.">
</p>

Un workflow enregistré transporte aussi sa propre pile. Utilise la variante Model and CLIP pour appliquer les deux branches.

---

<a name="studio-options"></a>

## Toutes les options

<details>
<summary><strong>Bibliothèque, recherche et filtres</strong></summary>

<div align="justify">

<p align="justify">Explore les dossiers et sous-dossiers de LoRAs de ComfyUI depuis la bibliothèque ou le sélecteur.</p>

- **Search LoRAs** recherche dans les noms, le fichier, le modèle de base, l’auteur, la catégorie et les tags.
- **Filters → Base models** permet de chercher par début de nom dans les modèles publics de Civitai et les noms de modèles locaux. Tape `kr` pour retrouver Krea et Kroma, puis coche les modèles à afficher. Le navigateur mémorise la sélection.
- Dans le menu **Categories** de la barre d’outils, recherche et coche les catégories à afficher. **Unassigned → Assign LoRAs** permet de classer plusieurs fiches sans catégorie en une fois.
- Le bouton **Category** d’un LoRA ouvre une liste à cocher avec **Artistic**, **Characters**, **NSFW**, **Styles** et la commande **+ New Category** en dernière ligne. Lorsqu’une catégorie est supprimée, les LoRA gardent leurs autres catégories et ne passent dans **Unassigned** que s’il n’en reste aucune.
- Filtre aussi par source (Local, Private, Civitai ou Mixed), favori ou présence d’un prompt positif ou négatif.
- **Expand** agrandit la bibliothèque. Le **+** de la barre latérale envoie le LoRA au seul loader du graphe même s’il est désélectionné. Avec plusieurs loaders, Studio cherche une destination parmi le node sélectionné et le dernier utilisé, ou te laisse choisir. **Rescan files** actualise le catalogue.

</div>

</details>

---

<details>
<summary><strong>Fiches, favoris et prompts</strong></summary>

<div align="justify">

<p align="justify">Garde sur chaque fiche de quoi reconnaître le LoRA, reprendre tes réglages et retrouver ce qui a marché.</p>

- **Details** affiche le fichier, la taille, la date, la version, les tags, la description et les notes disponibles.
- **Edit** permet de modifier le nom affiché, le modèle de base, la source, la force recommandée, la catégorie et les notes privées. **More fields** ajoute le nom original, la version, l’auteur, la description, les tags et les triggers.
- **Automatic** utilise la source détectée. **Private**, **Civitai** et **Mixed** sont manuels. Les fiches explicitement privées sont ignorées par la recherche automatique. **↺** restaure la valeur importée ou par défaut. Les modifications s’enregistrent automatiquement, avec **Save now** pour enregistrer immédiatement ou réessayer.
- **☆ / ★** bascule le favori. **Prompts** conserve deux prompts par défaut, positif et négatif, que tu peux copier depuis la fiche. **Relink missing file** réassocie un fichier à une fiche existante.

---

<p align="center">
  <img src="../media/edit-card.webp" width="600" alt="Formulaire de modification de fiche.">
</p>

<p align="center">
  <img src="../media/default-prompts.webp" width="600" alt="Éditeur des prompts par défaut.">
</p>

</div>

</details>

---

<details>
<summary><strong>Galerie et réglages par exemple</strong></summary>

<div align="justify">

<p align="justify">Conserve les images, vidéos et paramètres qui t’aident à reproduire tes essais.</p>

- Ajoute ou glisse des PNG, JPEG ou WebP. La galerie montre jusqu’à 15 exemples et privilégie la couverture, les ajouts personnels et les exemples modifiés. Les archives restent dans les exports.
- Navigue avec les miniatures ou **←/→**. Zoome avec **+/−** ou Ctrl/Cmd et la molette, utilise **0** pour ajuster ou double-clique pour agrandir.
- **Load full size** charge l’image originale de Civitai. **Play video** et **Expand video** lisent ou agrandissent un clip MP4 ou WebM importé.
- **Prompt & settings** permet d’éditer les prompts de l’exemple et ses réglages en texte ou JSON. Copie un prompt ou utilise **Use as default**. **Example actions** définit la couverture, déplace, légende, remplace un exemple local ou retire un exemple.

---

<p align="center">
  <img src="../media/gallery-actions.webp" width="600" alt="Actions sur un exemple de galerie.">
</p>

<p align="center">
  <img src="../media/example-settings.webp" width="600" alt="Éditeur des prompts et réglages d’un exemple.">
</p>

<p align="center">
  <img src="../media/gallery-video.webp" width="600" alt="Lecture d’un clip Civitai dans la galerie.">
</p>

</div>

</details>

---

<details>
<summary><strong>Civitai automatique et manuel</strong></summary>

<div align="justify">

<p align="justify">La bibliothèque et les piles fonctionnent sans compte. Les synchronisations conservent tes modifications locales.</p>

- **Auto Civitai lookup**, activé par défaut, recherche les fichiers non liés et admissibles par SHA-256 en arrière-plan.
- Lance **Look up by SHA-256** pour un seul fichier, ou **Link manually** avec une URL de modèle, une URL de version ou un identifiant de version.
- **Refresh** actualise une version liée. **Download examples for offline use** conserve les exemples distants visibles en cache. **Open on Civitai** ouvre la source et **Cancel sync** interrompt une opération en cours.

</div>

</details>

---

<details>
<summary><strong>Sauvegardes et outils</strong></summary>

<div align="justify">

<p align="justify">Le ZIP transporte aussi les médias en cache. Le JSON est plus léger si tu veux le catalogue et ses références.</p>

- **Export ZIP** inclut les fiches, presets, couvertures, ordre et médias en cache. Les poids restent dans les dossiers de modèles.
- **Export JSON** inclut le catalogue, les presets et les références aux médias. **Import backup** fusionne les fiches par identifiant ou chemin relatif en préservant les modifications locales et les presets déjà nommés.
- Si un exemple personnel visible a perdu son original, Studio arrête l’export ZIP. À l’import d’un ancien ZIP incomplet, Studio signale les exemples ignorés et importe le contenu disponible.
- Ajoute à nouveau le fichier original à l’identique pour retrouver l’exemple avec sa légende et son statut de couverture.
- **Tools → About** affiche le logo Seventh Moon Labs et une description du Studio.

<p align="center">
  <img src="../media/v058-backups.png" width="450" alt="Export ZIP ou JSON et import depuis la bibliothèque.">
</p>

</div>

</details>

---

<a name="studio-inspiration"></a>

## Inspiration

Le **Power Lora Loader** de rgthree était mon outil de référence. J’utilisais sa pile compacte, ses commandes par ligne et ses forces indépendantes pour le modèle et CLIP. J’ai créé Studio pour retrouver les derniers téléchargements et garder les prompts, couvertures et exemples des combinaisons qui me plaisaient.

C’est devenu une bibliothèque visuelle avec deux chargeurs, des groupes repliables, des triggers choisis et des presets réutilisables sur une autre installation.

[Power Lora Loader · rgthree](https://github.com/rgthree/rgthree-comfy#power-lora-loader)

---

<a name="studio-credits"></a>

## Crédits de la démo

Les LoRAs présentés sont disponibles gratuitement sur Civitai et ont été créés par **[dkpc69](https://civitai.com/user/dkpc69)**.

- [DC Weirdcore Arthouse Folklore Fantasy](https://civitai.com/models/3039756) et [DC Sci-Fi Grunge](https://civitai.com/models/3053219) · LoRA de la démo de la pile.
- [DC Organic Mechanical](https://civitai.com/models/3077304?modelVersionId=3507407) · LoRA de la galerie vidéo. Le clip importé dans la galerie est de [yajukun](https://civitai.com/user/yajukun).
- [DC 1980's Sword and Sorcery Movie](https://civitai.com/models/2395594?modelVersionId=3452387) · LoRA présenté dans la galerie et l’éditeur de prompts.

## Liens du projet

[Guide technique et API locale](../../README.fr.md) · [Guide utilisateur en anglais](../guide.md) · [Notes de la dernière version](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/latest) · [Signaler un problème](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/issues) · [Licence MIT](../../LICENSE)

**Seventh Moon Labs**
