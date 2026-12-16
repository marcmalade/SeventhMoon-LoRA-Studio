# Seventh Moon LoRA Studio

**新しく入れた LoRA を試し、スタックを組み替え、気に入った組み合わせを保存。** Seventh Moon LoRA Studio は、画像付きライブラリ、編集できるカード、2 種類のスタックローダーを ComfyUI に追加します。**File date · newest first** を選べば、最近のファイルを先頭に表示できます。

**0.5.8** · 検索を高速化し、スタック読み込み時のメモリ使用量を削減しました。専用の **Backups** メニューから **+ Add LoRA** でもエクスポートできます。復元はライブラリで行います。

<p align="center">
  <img src="../media/node-cutout-v051.png" width="489" alt="2 つの LoRA と独立した MODEL・CLIP 強度調整を備える ComfyUI の SML Power LoRA ノード。">
</p>

<p align="center">
  <a href="#studio-installation">インストール</a> · <a href="#studio-newest">新しいダウンロードを試す</a> · <a href="#studio-stack">スタックを作成して並べ替える</a> · <a href="#studio-presets">スタックの保存と再利用</a> · <a href="#studio-options">すべてのオプション</a> · <a href="#studio-inspiration">開発のきっかけ</a>
</p>
<p align="center">
  <a href="../../README.md">English</a> · <a href="fr.md">Français</a> · <a href="de.md">Deutsch</a> · <a href="zh-CN.md">简体中文</a> · <a href="ru.md">Русский</a> · <a href="es.md">Español</a>
</p>

---

<a name="studio-installation"></a>

## インストール

1. **ComfyUI Manager** で **Seventh Moon LoRA Studio** または `seventh-moon-lora-studio` を検索してインストールします。
2. ComfyUI を再起動します。サイドバーにある **SML LoRA Library** を開くか、ノードメニューの **Seventh Moon Labs** から **SML Power LoRA** を選びます。

最新版を直接インストールする場合は、リリースの ZIP を使用してください。ガイドには Git と Windows Portable での手順もあります。 [最新版の ZIP](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/latest/download/SeventhMoon-LoRA-Studio.zip) · [Comfy Registry](https://registry.comfy.org/publishers/seventh-moon-labs/nodes/seventh-moon-lora-studio) · [英語のユーザーガイド](../guide.md#installation)

---

<a name="studio-newest"></a>

## 新しいダウンロードを試す

1. ファイルを ComfyUI で設定している `loras` フォルダーのいずれかに置きます。
2. **SML LoRA Library** または **+ Add LoRA** を開き、**File date · newest first** を選びます。ファイル名で検索したり一覧をスクロールしたりせず、最近のファイルから試せます。表示されない場合は **Tools → Rescan files** を実行します。
3. ライブラリや選択画面で行またはタイルをクリックすると、選択中のノードに LoRA が追加されます。タイトルまたは **See** をクリックすると詳細カードが開きます。

並べ替えると一覧の先頭に戻り、日付順では各ファイルの更新日時が表示されます。サイドバーと選択画面の並び順はブラウザーに保存されます。コピー元の古いタイムスタンプが保持されているファイルは、その日時で並びます。

<p align="center">
  <img src="../media/picker-sort.webp" width="600" alt="ファイルの更新日時が新しい順に並んだ LoRA ライブラリ。">
</p>
<p align="center">
  <img src="../media/picker-tiles.webp" width="600" alt="ファイルの更新日時が新しい順に並んだ Add LoRA のタイル表示。">
</p>

<details>
<summary><strong>7 種類の並べ替え</strong></summary>

<div align="justify">

<p align="justify">ダウンロード直後のファイルはファイルの日時、編集したカードはカードの更新日時、容量が気になる場合はファイルサイズで探せます。</p>

- **Name · A–Z** と **Name · Z–A** は表示名の昇順と降順です。
- **File size · largest first** と **File size · smallest first** はファイルサイズ順です。
- **File date · newest first** と **File date · oldest first** はファイルの更新日時順です。
- **Card updates · newest first** は最近編集または同期したカードを先頭に表示します。


</div>

</details>

---

<a name="studio-stack"></a>

## スタックを作成して並べ替える

- **SML Power LoRA (Model Only)** はモデルローダーとサンプラー、または guider の間の `MODEL` 系統に接続します。各 LoRA の強度は 1 つです。
- **SML Power LoRA (Model and CLIP)** はローダーの `MODEL` と `CLIP` を受け取り、`CLIP` 出力をテキストエンコーダーへ接続します。LoRA ごとにモデルと CLIP の強度を別々に設定できます。

**強度を保ったまま適用順を変更できます。** 行の **…** から **Move up** または **Move down** を選びます。行を動かしても、**MODEL** と **CLIP** の強度、有効状態、カテゴリ、選択済みのトリガーワードは維持されます。

**Stack options → Group by category** で折りたたみ可能なカテゴリにまとめ、**Show application order** で適用順の一覧に戻せます。グループ化が変えるのは表示です。

### 操作デモ

SML ノードを選び、サイドバーの **+** または行をクリックします。デモでは LoRA の追加、強度の調整、順序の変更、プリセットの保存と読み込みを紹介します。

<p align="center">
  <a href="../media/library-to-stack.mp4"><img src="../media/library-to-stack-preview.gif" width="600" alt="サイドバーのプラスボタンで DC Sci-Fi Grunge を追加し、スタックの操作部分を拡大します。"></a>
</p>

[デモ全編を MP4 で見る](../media/library-to-stack.mp4) · [デモのクレジット](#studio-credits)

<details>
<summary><strong>スタックの操作とトリガーワード</strong></summary>

<div align="justify">

<p align="justify">スタック全体や 1 つの LoRA を切り替えて効果を比べ、後続ノードに渡す語を選べます。</p>

- **Enabled** はスタック全体、行のチェックボックスは個別の LoRA を切り替えます。どちらも設定は保持されます。
- **+ Add LoRA** で追加します。行の名前をクリックして入れ替えると、新しい LoRA の初期値が使われ、行の有効状態は維持されます。
- 強度は推奨値、未設定の場合は `1` から始まります。小数や負の値を入力でき、`0` でその系統をスキップします。**ⓘ → Apply to stack** で推奨するモデル強度を再適用します。
- **ⓘ** で **Selected triggers** 出力に含める語にチェックを入れます。有効な行から選択した語が出力されます。語をクリックするか、**Copy selected** で選択分をコピーできます。
- 行の **Set category** はワークフロー内のカテゴリを指定し、**Remove from stack** は行を削除します。**Expand all groups** と **Collapse all groups** は全グループをまとめて操作します。


</div>

</details>

---

<a name="studio-presets"></a>

## スタックの保存と再利用

1. **組み合わせを保存する。** **Stack options → Presets → Save current stack** で名前を付けます。LoRA、順序、強度、有効状態、選択した語、グループ化が保存されます。同名のプリセットを上書きする前に確認が表示されます。
2. **別のワークフローで読み込む。** 同じ ComfyUI インスタンスの別の SML ノードで **Presets** を開き、保存した名前をクリックします。そのノードの現在のスタックが置き換わります。**×** でプリセットを削除できます。
3. **別の ComfyUI へ移す。** **SML LoRA Library → Backups → Export ZIP** を実行し、移行先で **Import backup** を選びます。**Export JSON** にもプリセットと参照情報が含まれます。移行先の `loras` 以下に、同じ相対パスで LoRA の重みを配置してください。同名のプリセットがある場合は移行先の設定が残ります。

ワークフローを保存すると、そのスタックも保存されます。両方の系統に適用する場合は Model and CLIP ノードを使ってください。

---

<a name="studio-options"></a>

## すべてのオプション

<details>
<summary><strong>ライブラリ、検索、フィルター</strong></summary>

<div align="justify">

<p align="justify">サイドバーやノードの選択画面から ComfyUI の LoRA フォルダーとサブフォルダーを閲覧できます。</p>

- **Search LoRAs** は表示名、元の名前、ファイル名、ベースモデル、作者、カテゴリ、タグを検索します。
- **Base models** では複数のモデル系列を選べます。**Unassigned** は系列未設定、**Clear** は選択解除です。選択はブラウザーに保存されます。
- カテゴリ、出典（Local、Private、Civitai、Mixed）、お気に入り、正または負の既定プロンプトの有無で絞り込めます。
- **Expand** でライブラリを大きく開きます。名前をクリックするとカードが開き、サイドバーのコピーアイコンで相対ファイル名を取得できます。**Rescan files** は一覧を更新します。

---

<p align="center">
  <img src="../media/picker-filters.webp" width="600" alt="カテゴリを検索、選択、作成するメニュー。">
</p>

<p align="center">
  <img src="../media/picker-search.webp" width="600" alt="サムネイル付きの検索結果。">
</p>

<p align="center">
  <img src="../media/library-sidebar.webp" width="600" alt="ComfyUI のサイドバーライブラリ。">
</p>


</div>

</details>

---

<details>
<summary><strong>カード編集、お気に入り、プロンプト</strong></summary>

<div align="justify">

<p align="justify">タグ、推奨強度、トリガーワードや気に入ったプロンプトをカードにまとめられます。</p>

- **Details** ではファイル名、サイズ、更新日時、バージョン、タグ、説明、メモを確認できます。
- **Edit** で表示名、ベースモデル、出典、推奨強度、カテゴリ、個人メモを変更します。**More fields** では元の名前、バージョン、作者、説明、タグ、トリガーワードを編集できます。
- **Automatic** は検出した出典を使用します。**Private**、**Civitai**、**Mixed** に手動設定することもできます。明示的に **Private** にすると自動照会の対象外になります。**↺** は取り込んだ値または既定値に戻します。編集は自動保存され、**Save now** で即時保存や再試行ができます。
- **☆ / ★** でお気に入りを切り替えます。**Prompts** で正・負の既定プロンプトを保存してコピーできます。**Relink missing file** でカードをローカルファイルに再接続できます。

---

<p align="center">
  <img src="../media/lora-card.webp" width="600" alt="DC Dark Fantasy Style 11 のカードとギャラリー。">
</p>

<p align="center">
  <img src="../media/edit-card.webp" width="600" alt="LoRA カードの編集画面。">
</p>

<p align="center">
  <img src="../media/default-prompts.webp" width="600" alt="既定プロンプトの編集画面。">
</p>


</div>

</details>

---

<details>
<summary><strong>ギャラリーと作例の設定</strong></summary>

<div align="justify">

<p align="justify">画像や動画にプロンプトと生成設定を添えて、後から試し直せます。</p>

- PNG、JPEG、WebP を追加またはドラッグできます。作例は最大 15 件で、カバー、個人の作例、編集済みの作例を優先します。アーカイブ済みの作例もエクスポートに含まれます。
- サムネイルまたは **←/→** で移動し、**+/−** または Ctrl/Cmd とホイールで拡大縮小します。**0** で画面に合わせ、ダブルクリックで拡大表示します。
- **Load full size** で Civitai の元画像を読み込みます。**Play video** と **Expand video** で取り込んだ MP4 や WebM を再生・拡大できます。
- **Prompt & settings** で作例のプロンプトやテキストまたは JSON の設定を編集できます。プロンプトをコピーしたり **Use as default** で既定値にしたりできます。**Example actions** からカバー設定、並べ替え、キャプション、ローカル作例の差し替え、作例の削除を行えます。

---

<p align="center">
  <img src="../media/gallery-actions.webp" width="600" alt="ギャラリーの作例操作メニュー。">
</p>

<p align="center">
  <img src="../media/example-settings.webp" width="600" alt="作例のプロンプトと生成設定。">
</p>

<p align="center">
  <img src="../media/gallery-video.webp" width="600" alt="ギャラリー内で再生される Civitai 動画。">
</p>


</div>

</details>

---

<details>
<summary><strong>Civitai の自動照会と手動リンク</strong></summary>

<div align="justify">

<p align="justify">ライブラリとスタックはアカウントなしで利用できます。同期してもローカル編集は保持されます。</p>

- **Auto Civitai lookup** は既定で有効です。未リンクで条件を満たすファイルをバックグラウンドで SHA-256 によって照会します。
- 単体の照会には **Look up by SHA-256**、URL やバージョン ID を指定する場合は **Link manually** を使います。
- **Refresh** はリンク済みバージョンを更新し、**Download examples for offline use** は表示中のリモート作例をキャッシュします。**Open on Civitai** で出典を開き、**Cancel sync** で進行中の同期を中止できます。

---

<p align="center">
  <img src="../media/picker-tools.webp" width="600" alt="Civitai 自動照会の切り替え。">
</p>


</div>

</details>

---

<details>
<summary><strong>バックアップとライブラリツール</strong></summary>

<div align="justify">

<p align="justify">キャッシュ済みメディアも移すなら ZIP、カタログと参照情報だけなら JSON を選べます。</p>

- **Export ZIP** はカード、プリセット、カバー、順序、キャッシュ済みの作例を保存します。LoRA の重みはモデルフォルダーに残ります。
- **Export JSON** にはカタログ、プリセット、メディアへの参照が含まれます。**Import backup** は ID または相対パスを基にカードを統合し、既存の編集と同名のプリセットを保持します。
- 表示中の自分の作例に元ファイルがない場合、ZIP のエクスポートは中止されます。不完全な旧 ZIP を読み込むと、読み込めなかった作例が報告され、利用できるデータが復元されます。
- **Tools → About** では Seventh Moon Labs のロゴと Studio の説明が表示されます。


</div>

</details>

---

<a name="studio-inspiration"></a>

## 開発のきっかけ

rgthree の **Power Lora Loader** は、私がいつも使っていたノードです。コンパクトなスタック、行ごとの操作、モデルと CLIP それぞれの強度調整が作業の土台になりました。最近のダウンロードをすぐに見つけ、気に入った組み合わせのプロンプト、カバー、作例を残せるように Studio を作りました。

そこで、2 種類のローダーを備えたビジュアルライブラリを作りました。折りたためるグループ、選択式のトリガーワード、別の ComfyUI に移せる名前付きプリセットを用意しています。

[Power Lora Loader · rgthree](https://github.com/rgthree/rgthree-comfy#power-lora-loader)

---

<a name="studio-credits"></a>

## デモのクレジット

デモの LoRA は **[dkpc69](https://civitai.com/user/dkpc69)** が制作し、Civitai で無料公開されています。

- [DC Weirdcore Arthouse Folklore Fantasy](https://civitai.com/models/3039756) と [DC Sci-Fi Grunge](https://civitai.com/models/3053219) · スタックデモで使用。
- [DC Organic Mechanical](https://civitai.com/models/3077304?modelVersionId=3507407) · 動画ギャラリーで使用。取り込んだ動画は [yajukun](https://civitai.com/user/yajukun) によるものです。
- [DC Dark Fantasy Style 11](https://civitai.com/models/3071600?modelVersionId=3498918) · カードで使用。
- [DC 1980's Sword and Sorcery Movie](https://civitai.com/models/2395594?modelVersionId=3452387) · ギャラリーとプロンプト編集画面で使用。

## プロジェクトのリンク

[英語のユーザーガイド](../guide.md) · [最新版のリリースノート](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/latest) · [問題を報告](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/issues) · [MIT ライセンス](../../LICENSE)

**Seventh Moon Labs**
