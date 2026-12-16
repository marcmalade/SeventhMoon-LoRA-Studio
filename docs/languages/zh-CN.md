# Seventh Moon LoRA Studio

**试用最新下载的 LoRA，调整堆栈顺序，再保存满意的组合。** Seventh Moon LoRA Studio 为 ComfyUI 提供可视化库、可编辑卡片和两种堆栈加载器。选择 **File date · newest first**，最近的文件就会显示在顶部。

**0.5.8** · 搜索更快，加载 LoRA 堆栈时占用的内存更少。使用专门的 **Backups** 菜单，也可以从 **+ Add LoRA** 导出备份。请在资料库中恢复备份。

<p align="center">
  <img src="../media/node-cutout-v051.png" width="489" alt="ComfyUI 的 SML Power LoRA 节点，显示两个 LoRA 及独立的 MODEL 和 CLIP 强度控制。">
</p>

<p align="center">
  <a href="#studio-installation">安装</a> · <a href="#studio-newest">试用最新下载</a> · <a href="#studio-stack">构建并调整堆栈顺序</a> · <a href="#studio-presets">保存和复用堆栈</a> · <a href="#studio-options">全部选项</a> · <a href="#studio-inspiration">灵感来源</a>
</p>
<p align="center">
  <a href="../../README.md">English</a> · <a href="fr.md">Français</a> · <a href="de.md">Deutsch</a> · <a href="ja.md">日本語</a> · <a href="ru.md">Русский</a> · <a href="es.md">Español</a>
</p>

---

<a name="studio-installation"></a>

## 安装

1. 在 **ComfyUI Manager** 中搜索 **Seventh Moon LoRA Studio** 或 `seventh-moon-lora-studio` 并安装。
2. 重启 ComfyUI。在侧栏打开 **SML LoRA Library**，或在 **Seventh Moon Labs** 分类中找到 **SML Power LoRA**。

如需直接安装最新版本，请使用最新发布版的 ZIP。操作指南也包含 Git 和 Windows Portable 安装方法。 [最新版本 ZIP](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/latest/download/SeventhMoon-LoRA-Studio.zip) · [Comfy Registry](https://registry.comfy.org/publishers/seventh-moon-labs/nodes/seventh-moon-lora-studio) · [英文使用指南](../guide.md#installation)

---

<a name="studio-newest"></a>

## 试用最新下载

1. 将文件放入 ComfyUI 配置的任意一个 `loras` 文件夹。
2. 打开 **SML LoRA Library** 或 **+ Add LoRA**，选择 **File date · newest first**。最近的文件会出现在顶部，省去按文件名搜索和逐项滚动。若列表中没出现新文件，请用 **Tools → Rescan files**。
3. 在库或选择器中点击一行或一个磁贴，即可将 LoRA 添加到选中的节点。点击标题或 **See** 可打开详情卡片。

更改排序时，列表会回到顶部。日期模式显示各文件的修改日期，浏览器会为侧栏和选择器记住你的选择。复制时保留的旧时间戳仍用于排序。

<p align="center">
  <img src="../media/picker-sort.webp" width="600" alt="LoRA 库按文件修改日期降序排列。">
</p>
<p align="center">
  <img src="../media/picker-tiles.webp" width="600" alt="Add LoRA 选择器的磁贴视图，按文件修改日期从新到旧排列。">
</p>

<details>
<summary><strong>七种排序方式</strong></summary>

<div align="justify">

<p align="justify">按文件日期找新下载，按卡片更新时间找最近编辑的卡片，按文件大小查看最占空间的 LoRA。</p>

- **Name · A–Z** 和 **Name · Z–A** 按显示名称正序或倒序排列。
- **File size · largest first** 和 **File size · smallest first** 按文件大小排列。
- **File date · newest first** 和 **File date · oldest first** 按文件修改日期排列。
- **Card updates · newest first** 把最近编辑或同步的卡片放在前面。


</div>

</details>

---

<a name="studio-stack"></a>

## 构建并调整堆栈顺序

- **SML Power LoRA (Model Only)** 接在模型加载器与采样器或 guider 之间的 `MODEL` 分支上，每个 LoRA 有一个强度值。
- **SML Power LoRA (Model and CLIP)** 接收加载器的 `MODEL` 和 `CLIP`，将 `CLIP` 输出接到文本编码器。每个 LoRA 的模型强度和 CLIP 强度可以独立调整。

**保留参数，直接调整应用顺序。** 打开当前行的 **…** 菜单，选择 **Move up** 或 **Move down**。整行移动时会保留 **MODEL** 和 **CLIP** 强度、启用状态、分类以及选中的触发词。

使用 **Stack options → Group by category** 将条目放入可折叠的分组。点 **Show application order** 可回到按应用顺序排列的列表。分组只影响显示方式。

### 操作演示

先选中 SML 节点，再点击侧栏库中的 **+** 或某一行。演示展示如何添加 LoRA、调整强度、更改堆栈顺序，以及保存和加载预设。

<p align="center">
  <a href="../media/library-to-stack.mp4"><img src="../media/library-to-stack-preview.gif" width="600" alt="点击侧栏的加号添加 DC Sci-Fi Grunge，随后放大显示堆栈控件。"></a>
</p>

[观看完整 MP4](../media/library-to-stack.mp4) · [演示素材署名](#studio-credits)

<details>
<summary><strong>堆栈控制和触发词</strong></summary>

<div align="justify">

<p align="justify">可以对比整套组合或单个 LoRA，并选择要传递到下游的触发词。</p>

- **Enabled** 切换整个堆栈，行内复选框切换单个 LoRA。已有设置会保留。
- **+ Add LoRA** 添加 LoRA。点击行名可替换这一行的 LoRA，使用新 LoRA 的初始值，同时保留行的启用状态。
- 强度初始为卡片的推荐值，或默认 `1`。可以输入小数和负值。设为 `0` 会跳过对应分支。**ⓘ → Apply to stack** 将推荐强度重新应用到模型分支。
- 在 **ⓘ** 中勾选 **Selected triggers** 输出所需的词。输出汇集已启用条目中的选中词。点击单个词即可复制，也可用 **Copy selected**。
- 行菜单里的 **Set category** 为当前工作流设置分类，**Remove from stack** 从堆栈移除这一行。**Expand all groups** 和 **Collapse all groups** 可展开或折叠所有组。


</div>

</details>

---

<a name="studio-presets"></a>

## 保存和复用堆栈

1. **保存组合。** 选择 **Stack options → Presets → Save current stack** 并命名。预设保留 LoRA、行顺序、强度、启用状态、选中的触发词和分组。覆盖同名预设之前，Studio 会要求确认。
2. **在另一个工作流中加载。** 在同一 ComfyUI 实例的另一个 SML 节点中打开 **Presets**，点击已保存的名称。加载会替换该节点的当前堆栈。点击 **×** 可删除预设。
3. **迁移到另一套 ComfyUI。** 用 **SML LoRA Library → Backups → Export ZIP** 导出，然后在目标库选择 **Import backup**。**Export JSON** 同样包含预设及引用。请将 LoRA 权重放到目标安装中相同的 `loras` 相对路径。同名预设以目标库原有的为准。

保存工作流也会保留它自己的堆栈。如果需要同时应用到两个分支，请使用 Model and CLIP 节点。

---

<a name="studio-options"></a>

## 全部选项

<details>
<summary><strong>库、搜索和筛选</strong></summary>

<div align="justify">

<p align="justify">在侧栏库或节点选择器中浏览 ComfyUI 的 LoRA 文件夹及其子文件夹。</p>

- **Search LoRAs** 可匹配显示名称、原名、文件名、基础模型、作者、分类和标签。
- **Base models** 支持同时选择多个系列。**Unassigned** 显示未指定系列的卡片，**Clear** 清除选择。浏览器会记住已选系列。
- 可按分类、来源（Local、Private、Civitai 或 Mixed）、收藏以及是否有正向或负向默认提示词筛选。
- **Expand** 打开更大的库窗口。点击结果名称打开卡片，侧栏复制按钮可复制相对文件名。**Rescan files** 刷新目录。

---

<p align="center">
  <img src="../media/picker-filters.webp" width="600" alt="用于搜索、选择和创建类别的菜单。">
</p>

<p align="center">
  <img src="../media/picker-search.webp" width="600" alt="带缩略图的搜索结果。">
</p>

<p align="center">
  <img src="../media/library-sidebar.webp" width="600" alt="ComfyUI 侧栏中的 LoRA 库。">
</p>


</div>

</details>

---

<details>
<summary><strong>卡片、收藏和提示词</strong></summary>

<div align="justify">

<p align="justify">把好用的提示词、标签、推荐强度和触发词留在 LoRA 卡片上。</p>

- **Details** 显示可用的文件名、大小、修改日期、版本、标签、说明和备注。
- **Edit** 可修改显示名称、基础模型、来源、推荐强度、分类和私密备注。**More fields** 可修改原名、版本、作者、说明、标签和触发词。
- **Automatic** 使用检测到的来源，也可手动设为 **Private**、**Civitai** 或 **Mixed**。明确标为 **Private** 的卡片会跳过自动查询。**↺** 恢复导入值或默认值。编辑会自动保存，**Save now** 可立即保存或重试。
- 用 **☆ / ★** 收藏或取消收藏。用 **Prompts** 保存并复制正向和负向默认提示词。**Relink missing file** 为已有卡片重新关联本地文件。

---

<p align="center">
  <img src="../media/lora-card.webp" width="600" alt="DC Dark Fantasy Style 11 卡片和图库。">
</p>

<p align="center">
  <img src="../media/edit-card.webp" width="600" alt="LoRA 卡片编辑表单。">
</p>

<p align="center">
  <img src="../media/default-prompts.webp" width="600" alt="默认提示词编辑器。">
</p>


</div>

</details>

---

<details>
<summary><strong>图库和示例设置</strong></summary>

<div align="justify">

<p align="justify">为图像和视频留存提示词及生成设置，方便下次复现。</p>

- 可添加或拖入 PNG、JPEG 和 WebP。图库最多显示 15 个示例，优先保留封面、个人示例和已编辑的项目。归档示例仍包含在导出中。
- 用缩略图或 **←/→** 浏览，用 **+/−** 或 Ctrl/Cmd 加滚轮缩放，按 **0** 适应窗口，双击可放大显示。
- **Load full size** 加载 Civitai 原图。**Play video** 和 **Expand video** 可播放或放大导入的 MP4、WebM。
- **Prompt & settings** 可编辑示例提示词，以及文本或 JSON 格式的参数。可复制提示词或选择 **Use as default**。在 **Example actions** 中可设置封面、移动、添加说明、替换本地示例或移除示例。

---

<p align="center">
  <img src="../media/gallery-actions.webp" width="600" alt="图库示例管理菜单。">
</p>

<p align="center">
  <img src="../media/example-settings.webp" width="600" alt="示例的提示词和生成设置。">
</p>

<p align="center">
  <img src="../media/gallery-video.webp" width="600" alt="图库播放器正在播放 Civitai 视频。">
</p>


</div>

</details>

---

<details>
<summary><strong>Civitai 自动和手动查询</strong></summary>

<div align="justify">

<p align="justify">无需账号也能使用本地库和堆栈。同步会保留已有的本地修改。</p>

- **Auto Civitai lookup** 默认开启，在后台用 SHA-256 查询符合条件且尚未关联的文件。
- 用 **Look up by SHA-256** 单独查找一个文件，或用 **Link manually** 输入模型 URL、版本 URL 或版本 ID。
- **Refresh** 更新已关联版本。**Download examples for offline use** 缓存当前可见的远程示例。**Open on Civitai** 打开来源页面，**Cancel sync** 取消正在进行的同步。

---

<p align="center">
  <img src="../media/picker-tools.webp" width="600" alt="Civitai 自动查询开关。">
</p>


</div>

</details>

---

<details>
<summary><strong>备份和库工具</strong></summary>

<div align="justify">

<p align="justify">ZIP 可连同缓存媒体一起打包。JSON 适合只转移目录、预设和引用。</p>

- **Export ZIP** 保存卡片、预设、封面、顺序和缓存示例。LoRA 权重仍在模型文件夹中。
- **Export JSON** 包含目录、预设和媒体引用。**Import backup** 按 ID 或相对路径合并卡片，并保留本地修改和目标已有的同名预设。
- 如果可见的个人示例缺少原始文件，ZIP 导出会停止。导入不完整的旧 ZIP 时，Studio 会提示跳过了哪些示例，并导入其余内容。
- **Tools → About** 显示 Seventh Moon Labs 标志和简要说明。


</div>

</details>

---

<a name="studio-inspiration"></a>

## 灵感来源

rgthree 的 **Power Lora Loader** 一直是我的常用工具。紧凑的堆栈、逐行控制，以及独立的模型和 CLIP 强度，影响了我的操作习惯。我制作 Studio，是为了更快找到最近下载的文件，并保存喜欢的组合对应的提示词、封面和示例。

于是我做出了这套可视化库和两种专用加载器，加入了分组、可选触发词，还有可以带到另一套 ComfyUI 的命名预设。

[Power Lora Loader · rgthree](https://github.com/rgthree/rgthree-comfy#power-lora-loader)

---

<a name="studio-credits"></a>

## 演示素材署名

演示中的 LoRA 由 **[dkpc69](https://civitai.com/user/dkpc69)** 制作，可在 Civitai 免费下载。

- [DC Weirdcore Arthouse Folklore Fantasy](https://civitai.com/models/3039756) 和 [DC Sci-Fi Grunge](https://civitai.com/models/3053219) · 用于堆栈演示。
- [DC Organic Mechanical](https://civitai.com/models/3077304?modelVersionId=3507407) · 用于视频图库。导入图库的视频由 [yajukun](https://civitai.com/user/yajukun) 发布。
- [DC Dark Fantasy Style 11](https://civitai.com/models/3071600?modelVersionId=3498918) · 用于示例卡片。
- [DC 1980's Sword and Sorcery Movie](https://civitai.com/models/2395594?modelVersionId=3452387) · 用于图库和提示词编辑器。

## 项目链接

[英文使用指南](../guide.md) · [最新版本的发布说明](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/latest) · [报告问题](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/issues) · [MIT 许可证](../../LICENSE)

**Seventh Moon Labs**
