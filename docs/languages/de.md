# Seventh Moon LoRA Studio

**Teste deine neuesten LoRAs, ändere die Reihenfolge und speichere das Ergebnis.** Seventh Moon LoRA Studio ergänzt ComfyUI um eine visuelle Bibliothek, bearbeitbare Karten und zwei Stack-Loader. **File date · newest first** bringt neue Downloads nach oben.

**0.5.8** · Schnellere Suche, schlankere Stacks und ein eigenes Menü **Backups**. Der Export ist auch in **+ Add LoRA** möglich. Zum Wiederherstellen öffne die Bibliothek.

<p align="center">
  <img src="../media/v058-node.png" width="439" alt="SML Power LoRA in ComfyUI mit zwei LoRAs und getrennten Reglern für MODEL und CLIP.">
</p>

<p align="center">
  <a href="#studio-installation">Installation</a> · <a href="#studio-newest">Neue Downloads testen</a> · <a href="#studio-stack">Stack aufbauen und umsortieren</a> · <a href="#studio-presets">Stack speichern und wiederverwenden</a> · <a href="#studio-options">Alle Optionen</a> · <a href="#studio-inspiration">Inspiration</a>
</p>
<p align="center">
  <a href="../../README.md">English</a> · <a href="fr.md">Français</a> · <a href="zh-CN.md">简体中文</a> · <a href="ja.md">日本語</a> · <a href="ru.md">Русский</a> · <a href="es.md">Español</a>
</p>

---

<a name="studio-installation"></a>

## Installation

1. Suche im **ComfyUI Manager** nach **Seventh Moon LoRA Studio** oder `seventh-moon-lora-studio` und installiere das Paket.
2. Starte ComfyUI neu. Öffne **SML LoRA Library** in der Seitenleiste oder suche **SML Power LoRA** in der Kategorie **Seventh Moon Labs**.

Das ZIP enthält die aktuelle Version für die direkte Installation. Das Handbuch beschreibt auch Git und Windows Portable. [ZIP der aktuellen Version](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/latest/download/SeventhMoon-LoRA-Studio.zip) · [Comfy Registry](https://registry.comfy.org/publishers/seventh-moon-labs/nodes/seventh-moon-lora-studio) · [Handbuch auf Englisch](../guide.md#installation)

---

<a name="studio-newest"></a>

## Neue Downloads testen

1. Lege die Datei in einem der in ComfyUI konfigurierten `loras`-Ordner ab.
2. Öffne **SML LoRA Library** oder **+ Add LoRA** und wähle **File date · newest first**. Neue Dateien stehen oben, ohne Suche nach Dateinamen oder langes Scrollen. Falls eine Datei fehlt, nutze **Tools → Rescan files**.
3. Klicke in der Bibliothek oder im Picker auf die Zeile oder Kachel, um die LoRA zur ausgewählten Node hinzuzufügen. Der Titel und **See** öffnen die Karte.

Beim Wechsel der Sortierung springt die Liste nach oben. Der Browser merkt sich die Sortierung für Bibliothek und Picker. Die Datumsansicht zeigt die letzte Änderung jeder Datei. Beim Kopieren beibehaltene Zeitstempel gelten weiter.

<p align="center">
  <img src="../media/v058-library.png" width="782" alt="Nach Dateidatum sortierte Bibliothek, zwei LoRAs und die Menüs für Zeile und Stack.">
</p>

Bei leerer Trefferliste setzt **Clear search and filters** die Suche zurück. Ausgeblendete Kategorien bleiben verborgen.

<details>
<summary><strong>Alle 11 Sortieroptionen</strong></summary>

<div align="justify">

<p align="justify">Finde neue Downloads anhand des Dateidatums, bearbeitete Karten anhand ihrer Aktualisierung und große Adapter anhand der Dateigröße.</p>

- **Name · A–Z** und **Name · Z–A** sortieren nach Anzeigename.
- **File size · largest first** und **File size · smallest first** sortieren nach Dateigröße.
- **File date · newest first** und **File date · oldest first** sortieren nach Änderungsdatum der Datei.
- **Card updates · newest first** bringt zuletzt bearbeitete oder synchronisierte Karten nach oben.
- **Base model · A–Z / Z–A** · **Category · A–Z / Z–A** — Sortiere auch nach Basismodell oder Kategorie, jeweils auf- oder absteigend.

</div>

</details>

---

<a name="studio-stack"></a>

## Stack aufbauen und umsortieren

- **SML Power LoRA (Model Only)** verbindet den `MODEL`-Zweig zwischen Modell-Loader und Sampler oder Guider. Jede LoRA hat eine Stärke.
- **SML Power LoRA (Model and CLIP)** nimmt `MODEL` und `CLIP` vom Loader auf. Verbinde den `CLIP`-Ausgang mit dem Textencoder. Modell- und CLIP-Stärke sind pro LoRA getrennt.

**Ändere die Anwendungsreihenfolge und behalte die Werte.** Öffne das Menü **…** der Zeile und wähle **Move up** oder **Move down**. Die Zeile behält ihre **MODEL**- und **CLIP**-Stärken, ihren Ein/Aus-Status, ihre Kategorie und die ausgewählten Trigger.

Nutze **Stack options → Group by category** für einklappbare Gruppen. **Show application order** zeigt die flache Anwendungsreihenfolge. Das Gruppieren ändert die Darstellung.

### So sieht es aus

Wähle die SML-Node aus und klicke in der Seitenleiste auf **+** oder auf eine Zeile. Die Demo zeigt das Hinzufügen, die Stärke-Regler, die Reihenfolge im Stack und das Speichern und Laden eines Presets.

<p align="center">
  <a href="../media/library-to-stack.mp4"><img src="../media/library-to-stack-preview.gif" width="600" alt="DC Sci-Fi Grunge wird über das Plus in der Seitenleiste hinzugefügt. Danach folgt eine Nahaufnahme der Stack-Regler."></a>
</p>

[Vollständiges MP4 ansehen](../media/library-to-stack.mp4) · [Mitwirkende an der Demo](#studio-credits)

<details>
<summary><strong>Stack-Steuerung und Trigger</strong></summary>

<div align="justify">

<p align="justify">Schalte einzelne Adapter oder den ganzen Stack um und entscheide, welche Trigger an den Workflow gehen.</p>

- **Enabled** schaltet den Stack, das Kästchen in der Zeile eine einzelne LoRA. Die Einstellungen bleiben erhalten.
- **+ Add LoRA** fügt hinzu. Ein Klick auf den Zeilennamen tauscht die LoRA aus, übernimmt ihre Vorgaben und behält den Ein/Aus-Status.
- Die Stärke startet beim empfohlenen Wert oder bei `1`. Dezimal- und negative Werte sind möglich. `0` lässt den Zweig aus. **ⓘ → Apply to stack** übernimmt die empfohlene Modellstärke.
- In **ⓘ** wählst du Wörter für **Selected triggers** aus. Der Ausgang sammelt ausgewählte Wörter aktiver Zeilen. Kopiere ein Wort einzeln oder alle gewählten mit **Copy selected**.
- Unter **…** kannst du **Set category** und **Remove from stack** nutzen. **Expand all groups** und **Collapse all groups** öffnen oder schließen alle Gruppen.

</div>

</details>

---

Öffne mit **See** eine Karte. Unter **Prompt & settings** kannst du mit **Copy prompt** einen Prompt ausprobieren oder ihn mit **Use as default** als Standard speichern.

<p align="center">
  <img src="../media/v058-card.png" width="860" alt="Karte für DC Weirdcore Arthouse Folklore Fantasy mit Trigger, Tags und Beispiel von dkpc69.">
</p>

---

<a name="studio-presets"></a>

## Stack speichern und wiederverwenden

1. **Eine Kombination speichern.** Wähle **Stack options → Presets → Save current stack** und gib ihr einen Namen. LoRAs, Reihenfolge, Stärken, Schalter, Trigger und Gruppierung bleiben erhalten. Studio fragt nach, bevor es ein gleichnamiges Preset ersetzt.
2. **In einem anderen Workflow laden.** Öffne auf derselben ComfyUI-Instanz **Presets** an einer anderen SML-Node und wähle den Namen. Das ersetzt deren aktuellen Stack. Mit **×** löschst du das Preset.
3. **Auf eine andere Installation übertragen.** Wähle **SML LoRA Library → Backups → Export ZIP** und am Ziel **Import backup**. **Export JSON** enthält ebenfalls Presets und Referenzen. Lege die LoRA-Gewichte am Ziel unter denselben relativen `loras`-Pfaden ab. Bei Namensgleichheit bleibt das Preset am Ziel erhalten.

<p align="center">
  <img src="../media/v058-presets.png" width="450" alt="Stack speichern oder Grunge + Weirdcore laden.">
</p>

Ein gespeicherter Workflow enthält auch seinen Stack. Verwende die Model-and-CLIP-Node, wenn du beide Zweige anwenden willst.

---

<a name="studio-options"></a>

## Alle Optionen

<details>
<summary><strong>Bibliothek, Suche und Filter</strong></summary>

<div align="justify">

<p align="justify">Durchsuche ComfyUIs LoRA-Ordner und Unterordner in der Seitenleiste oder im Picker.</p>

- **Search LoRAs** durchsucht Anzeigename, ursprünglichen Namen, Dateiname, Basismodell, Autor, Kategorie und Tags.
- Unter **Base models** kannst du mehrere Familien wählen. **Unassigned** zeigt Karten ohne Familie. **Clear** setzt die Auswahl zurück, die sonst im Browser gespeichert bleibt.
- Filtere nach Kategorie, Quelle (Local, Private, Civitai oder Mixed), Favoriten oder vorhandenem Standardprompt.
- **Expand** öffnet die Bibliothek größer. Klicke den Namen für die Karte oder das Kopiersymbol für den relativen Dateinamen. **Rescan files** aktualisiert den Katalog.

</div>

</details>

---

<details>
<summary><strong>Karten, Favoriten und Prompts</strong></summary>

<div align="justify">

<p align="justify">Hinterlege zu jeder LoRA ihre Stärken, Stichwörter und die Prompts, die bei deinen Tests funktioniert haben.</p>

- **Details** zeigt Datei, Größe, Änderungsdatum, Version, Tags, Beschreibung und Notizen, soweit vorhanden.
- Über **Edit** bearbeitest du Anzeigename, Basismodell, Quelle, empfohlene Stärke, Kategorie und private Notizen. **More fields** enthält Originalname, Version, Autor, Beschreibung, Tags und Trigger.
- **Automatic** verwendet die erkannte Quelle. **Private**, **Civitai** und **Mixed** sind manuelle Optionen. Explizit private Karten sind vom automatischen Abgleich ausgenommen. **↺** stellt den importierten oder Standardwert wieder her. Änderungen werden automatisch gespeichert. **Save now** speichert sofort oder versucht es erneut.
- **☆ / ★** schaltet Favoriten um. Speichere und kopiere unter **Prompts** einen positiven und einen negativen Standardprompt. **Relink missing file** verbindet eine Karte wieder mit einer lokalen Datei.

---

<p align="center">
  <img src="../media/edit-card.webp" width="600" alt="Formular zum Bearbeiten der Karte.">
</p>

<p align="center">
  <img src="../media/default-prompts.webp" width="600" alt="Editor für Standardprompts.">
</p>

</div>

</details>

---

<details>
<summary><strong>Galerie und Beispieleinstellungen</strong></summary>

<div align="justify">

<p align="justify">Bewahre Beispiele mit ihren Prompts und Generierungseinstellungen auf.</p>

- Füge PNG, JPEG und WebP hinzu oder ziehe sie in die Galerie. Bis zu 15 Beispiele sind sichtbar, mit Vorrang für Cover, eigene Bilder und bearbeitete Beispiele. Archivierte Beispiele bleiben in Exporten.
- Navigiere per Vorschaubild oder **←/→**. Zoome mit **+/−** oder Strg/Cmd und Mausrad, passe mit **0** ein und vergrößere per Doppelklick.
- **Load full size** lädt das Civitai-Original. **Play video** und **Expand video** spielen oder vergrößern importierte MP4- oder WebM-Clips.
- **Prompt & settings** bearbeitet Prompts und Einstellungen als Text oder JSON. Kopiere sie oder nutze **Use as default**. **Example actions** legt das Cover fest, verschiebt, beschriftet, ersetzt lokale Beispiele oder entfernt sie.

---

<p align="center">
  <img src="../media/gallery-actions.webp" width="600" alt="Menü für ein Galeriebeispiel.">
</p>

<p align="center">
  <img src="../media/example-settings.webp" width="600" alt="Prompts und Einstellungen für ein Beispiel.">
</p>

<p align="center">
  <img src="../media/gallery-video.webp" width="600" alt="Civitai-Video in der Galerie.">
</p>

</div>

</details>

---

<details>
<summary><strong>Automatische und manuelle Civitai-Suche</strong></summary>

<div align="justify">

<p align="justify">Bibliothek und Stacks funktionieren ohne Konto. Beim Abgleich bleiben lokale Änderungen erhalten.</p>

- **Auto Civitai lookup** ist standardmäßig aktiv und sucht geeignete, unverknüpfte LoRAs im Hintergrund per SHA-256.
- Nutze **Look up by SHA-256** für eine einzelne Datei oder **Link manually** mit Modell-URL, Versions-URL oder Versions-ID.
- **Refresh** aktualisiert eine verknüpfte Version. **Download examples for offline use** speichert sichtbare Beispiele im Cache. **Open on Civitai** öffnet die Quelle und **Cancel sync** bricht einen laufenden Abgleich ab.

</div>

</details>

---

<details>
<summary><strong>Backups und Bibliothekswerkzeuge</strong></summary>

<div align="justify">

<p align="justify">Wähle ZIP für den Katalog mit zwischengespeicherten Medien und JSON für einen kleineren Katalogexport.</p>

- **Export ZIP** enthält Karten, Presets, Cover, Reihenfolge und Cache-Medien. LoRA-Gewichte bleiben in den Modellordnern.
- **Export JSON** enthält Karten, Presets und Medienreferenzen. **Import backup** führt Karten anhand der ID oder des relativen Pfads zusammen und erhält lokale Änderungen und gleichnamige Presets.
- Fehlt das Original eines sichtbaren eigenen Beispiels, stoppt der ZIP-Export. Beim Import eines älteren ZIPs meldet Studio die übersprungenen Beispiele und lädt die vorhandenen Inhalte.
- Füge dieselbe Originaldatei erneut hinzu, um das Beispiel mit Bildunterschrift und Coverauswahl wiederherzustellen.
- **Tools → About** zeigt das Seventh Moon Labs-Logo und eine kurze Beschreibung.

<p align="center">
  <img src="../media/v058-backups.png" width="450" alt="ZIP oder JSON exportieren und ein Backup aus der Bibliothek importieren.">
</p>

</div>

</details>

---

<a name="studio-inspiration"></a>

## Inspiration

Der **Power Lora Loader** von rgthree war mein Standardwerkzeug. Sein kompakter Stack, die Steuerung pro Zeile und die getrennten Stärken für Modell und CLIP haben meine Arbeit geprägt. Ich habe Studio entwickelt, um neue Downloads schnell wiederzufinden und Prompts, Cover und Beispiele zu gelungenen Kombinationen aufzubewahren.

Daraus wurde eine visuelle Bibliothek mit zwei Loadern, einklappbaren Gruppen, gezielt ausgewählten Triggern und Presets für andere ComfyUI-Installationen.

[Power Lora Loader · rgthree](https://github.com/rgthree/rgthree-comfy#power-lora-loader)

---

<a name="studio-credits"></a>

## Mitwirkende an der Demo

Die gezeigten LoRAs wurden von **[dkpc69](https://civitai.com/user/dkpc69)** erstellt und sind auf Civitai kostenlos verfügbar.

- [DC Weirdcore Arthouse Folklore Fantasy](https://civitai.com/models/3039756) und [DC Sci-Fi Grunge](https://civitai.com/models/3053219) · LoRAs in der Stack-Demo.
- [DC Organic Mechanical](https://civitai.com/models/3077304?modelVersionId=3507407) · LoRA in der Videogalerie. Der importierte Galerieclip stammt von [yajukun](https://civitai.com/user/yajukun).
- [DC 1980's Sword and Sorcery Movie](https://civitai.com/models/2395594?modelVersionId=3452387) · LoRA in der Galerie und im Prompt-Editor.

## Projektlinks

[Handbuch auf Englisch](../guide.md) · [Versionshinweise zur aktuellen Version](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/latest) · [Problem melden](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/issues) · [MIT-Lizenz](../../LICENSE)

**Seventh Moon Labs**
