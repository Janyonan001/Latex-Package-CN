# pdftocairo 中文手册

> 译自 TeX Live 2026 随附文档 `texmf-dist/doc/support/wintools/pdftocairo.pdf`
> （poppler 工具手册页，原文版权 1996–2004 Glyph & Cog, LLC，2005–2011 The Poppler Developers）

## 名称

pdftocairo —— 使用 cairo 将 PDF 转换为 PNG / JPEG / TIFF / PDF / PS / EPS / SVG

## 用法概要

```
pdftocairo [选项] PDF文件 [输出文件]
```

## 说明

pdftocairo 借助 poppler PDF 库的 cairo 输出设备，把 PDF 文件转换为下列任一输出格式：

- PNG（便携式网络图形）
- JPEG（JPEG 交换格式）
- TIFF（标记图像文件格式）
- PDF（便携式文档格式）
- PS（PostScript）
- EPS（封装 PostScript）
- SVG（可缩放矢量图形）
- Windows 打印机

pdftocairo 读取 PDF 文件（`PDF-file`），写入 `output-file`。图像格式（PNG、JPEG、TIFF）为每页各生成一个文件，文件名在 `output-file` 之后附加页码和文件类型后缀；若与图像格式一同使用 `-singlefile`，则只附加文件类型后缀。当输出格式为矢量格式（PDF、PS、EPS、SVG）时，`output-file` 就是完整文件名。

若 `PDF-file` 为 `-`，则从标准输入读取 PDF。若 `output-file` 为 `-`，输出文件将写入标准输出；除非使用了 `-singlefile`，否则图像格式不能使用标准输出。若未指定 `output-file`，输出文件名将根据 `PDF-file` 的文件名派生。

并非所有选项对所有输出格式都有效。必须且只能指定一个输出格式选项（`-png`、`-jpeg`、`-tiff`、`-pdf`、`-print`、`-ps`、`-eps` 或 `-svg`）。

分辨率选项（`-r`、`-rx`、`-ry`）设定图像输出格式的分辨率。图像尺寸取决于 PDF 页面尺寸和该分辨率。对于矢量输出，页面中无法被输出格式原生表示的区域（例如 PS 中的半透明效果）将按分辨率选项指定的分辨率进行栅格化。

`-scale-to` 系列选项可用于设定固定的图像尺寸，此时图像分辨率会随页面尺寸变化。

裁剪选项（`-x`、`-y`、`-W`、`-H`）在图像格式中以像素为单位，在矢量格式中以 PostScript 点（1/72 英寸）为单位。矢量输出配合裁剪时，裁剪区域默认居中；若使用 `-nocenter`，则裁剪区域位于左上角（SVG）或左下角（PDF、PS、EPS）。

## 选项

**`-png`** 生成 PNG 文件。

**`-jpeg`** 生成 JPEG 文件。另见 `-jpegopt`。

**`-tiff`** 生成 TIFF 文件。

**`-pdf`** 生成 PDF 文件。

**`-ps`** 生成 PS 文件。

**`-eps`** 生成 EPS 文件。EPS 文件只包含单个图像，因此对多页 PDF 使用该选项时，必须用 `-f` 和 `-l` 指定某一单页。页面尺寸选项（`-origpagesizes`、`-paper`、`-paperw`、`-paperh`）不能与该选项一起使用。

**`-svg`** 生成 SVG（可缩放矢量图形）文件。

**`-print`**（仅 Windows）打印到系统打印机。另见 `-printer` 和 `-printopt`。若未指定输出文件，输出将发送到打印机。该选项不能与输出文件 `-` 一起使用。

**`-printdlg`**（仅 Windows）打印到系统打印机。显示打印对话框，以便在打印前修改打印选项。

**`-f`** *number*　指定要转换的第一页。

**`-l`** *number*　指定要转换的最后一页。

**`-o`** 仅生成奇数页。

**`-e`** 仅生成偶数页。

**`-singlefile`** 只写入第一页，且不添加数字编号。

**`-r`** *number*　指定图像文件（或矢量输出中的栅格化区域）的 X、Y 方向分辨率，单位为每英寸像素数。默认 150 PPI。

**`-rx`** *number*　指定图像文件（或矢量输出中的栅格化区域）的 X 方向分辨率，单位为每英寸像素数。默认 150 PPI。

**`-ry`** *number*　指定图像文件（或矢量输出中的栅格化区域）的 Y 方向分辨率，单位为每英寸像素数。默认 150 PPI。

**`-scale-to`** *number*　将每页的长边（横向页取宽度，纵向页取高度）缩放至 *number* 像素以内。短边尺寸由页面长宽比决定（仅 PNG/JPEG/TIFF）。

**`-scale-to-x`** *number*　将每页在水平方向缩放至 *number* 像素以内。若 `-scale-to-y` 设为 -1，则垂直尺寸由页面长宽比决定（仅 PNG/JPEG/TIFF）。

**`-scale-to-y`** *number*　将每页在垂直方向缩放至 *number* 像素以内。若 `-scale-to-x` 设为 -1，则水平尺寸由页面长宽比决定（仅 PNG/JPEG/TIFF）。

**`-x`** *number*　指定裁剪区域左上角的 x 坐标，单位为像素（图像输出）或点（矢量输出）。

**`-y`** *number*　指定裁剪区域左上角的 y 坐标，单位为像素（图像输出）或点（矢量输出）。

**`-W`** *number*　指定裁剪区域的宽度，单位为像素（图像输出）或点（矢量输出），默认值为 0。

**`-H`** *number*　指定裁剪区域的高度，单位为像素（图像输出）或点（矢量输出），默认值为 0。

**`-sz`** *number*　指定方形裁剪区域的边长，单位为像素（图像输出）或点（矢量输出），等效于同时设置 `-W` 和 `-H`。

**`-cropbox`** 生成文件时使用 CropBox 而非 MediaBox（仅 PNG/JPEG/TIFF）。

**`-mono`** 生成单色文件（仅 PNG 和 TIFF）。

**`-gray`** 生成灰度文件（仅 PNG、JPEG 和 TIFF）。

**`-antialias`** 设置图像文件（或矢量输出中的栅格化区域）中文字与绘图所用的 cairo 抗锯齿选项。可选值：

- `default`　使用目标设备的默认抗锯齿方式。未指定 `-antialias` 时即为该默认设置。
- `none`　禁用抗锯齿。
- `gray`　使用灰度色阶进行单色抗锯齿。
- `subpixel`　利用 LCD 等设备上子像素的排列次序进行抗锯齿。
- `fast`　提示后端进行一定程度的抗锯齿，但优先考虑速度而非质量。
- `good`　后端应在质量与性能之间取得平衡。
- `best`　提示后端以最高质量渲染，必要时牺牲速度。

**`-transp`** 使用透明页面底色而非白色（仅 PNG 和 TIFF）。

**`-icc`** *icc-file*　使用指定的 ICC 文件作为输出色彩配置文件（仅 PNG）。该配置文件将被嵌入 PNG 文件中。

**`-jpegopt`** *jpeg-options*　与 `-jpeg` 一起使用时，接受一组用于控制 JPEG 压缩的选项。可用选项见"JPEG 选项"一节。

**`-level2`** 生成 Level 2 PostScript（仅 PS）。

**`-level3`** 生成 Level 3 PostScript（仅 PS）。该级别启用全部 Level 2 特性，并增加阴影图案（shading patterns）与蒙版图像（masked images）。这是默认设置。

**`-origpagesizes`** 该选项等同于 `-paper match`。

**`-paper`** *size*　将纸张尺寸设为 `letter`、`legal`、`A4` 或 `A3` 之一（仅 PS、PDF、SVG）。也可设为 `match`，此时每页纸张尺寸与 PDF 文件中指定的尺寸一致。若未指定 `-paper`、`-paperw` 或 `-paperh`，默认行为即匹配纸张尺寸。

**`-paperw`** *size*　设置纸张宽度，单位为点（仅 PS、PDF、SVG）。

**`-paperh`** *size*　设置纸张高度，单位为点（仅 PS、PDF、SVG）。

**`-nocrop`** 默认情况下，输出会按 PDF 文件中指定的 CropBox 进行裁剪。该选项禁用裁剪（仅 PS、PDF、SVG）。

**`-expand`** 将小于纸张的 PDF 页面放大以填满纸张（仅 PS、PDF、SVG）。默认情况下这类页面不做缩放。

**`-noshrink`** 不缩放大于纸张的 PDF 页面（仅 PS、PDF、SVG）。默认情况下，大于纸张的页面会被缩小以适配。

**`-nocenter`** 默认情况下，小于纸张的 PDF 页面（在任何缩放之后）会在纸张上居中。该选项改为将其与纸张左下角对齐（仅 PS、PDF、SVG）。

**`-duplex`** 在 PostScript 文件中添加 `%IncludeFeature: *Duplex DuplexNoTumble` DSC 注释（仅 PS），用以通知打印管理器启用双面打印。

**`-printer`** *printer-name*　（仅 Windows）与 `-print` 一起使用时，指定所用打印机的名称，而不使用系统默认打印机。

**`-printopt`** *printer-options*　（仅 Windows）与 `-print` 一起使用时，接受一组用于配置打印机的选项。可用选项见"Windows 打印机选项"一节。

**`-setupdlg`**（仅 Windows）与 `-print` 一起使用时，显示打印机属性对话框，以便在打印前修改打印设置。将采用打印属性对话框中选定的纸张尺寸，但指定了 `-origpagesizes` 时除外。

**`-opw`** *password*　指定 PDF 文件的所有者密码。提供该密码将绕过所有安全限制。

**`-upw`** *password*　指定 PDF 文件的用户密码。

**`-q`** 不打印任何消息或错误。

**`-v`** 打印版权与版本信息。

**`-h`** 打印用法信息（`-help` 与 `--help` 等价）。

## 退出码

poppler 系列工具使用以下退出码：

- `0`　无错误。
- `1`　打开 PDF 文件出错。
- `2`　打开输出文件出错。
- `3`　与 PDF 权限相关的错误。
- `4`　与 ICC 配置文件相关的错误。
- `99`　其他错误。

## JPEG 选项

指定 JPEG 输出时，可用 `-jpegopt` 控制 JPEG 压缩参数。其参数形式为 `"<opt>=<val>[,<opt>=<val>]"`。目前可用的选项有：

**`quality`** 选择 JPEG 质量值，取值必须为 0 到 100 之间的整数。

**`progressive`** 选择是否输出渐进式 JPEG。可选值为 `y` 或 `n`，分别表示渐进式（是）与非渐进式（否）。

**`optimize`** 设置是否为 JPEG 输出计算最优 Huffman 编码表。这会使文件更小，但需要对数据多做一遍处理。取值必须为 `y` 或 `n`；取 `y` 时执行优化，否则使用默认 Huffman 表。

## Windows 打印机选项

在 Windows 中，可用 `-print` 选项直接打印到系统打印机。此外，可用 `-printopt` 选项配置打印机。其参数形式为 `"<opt>=<val>[,<opt>=<val>]"`。目前可用的选项有：

**`source`** 选择要使用的进纸盒。可选值为 `upper`、`onlyone`、`lower`、`middle`、`manual`、`envelope`、`envmanual`、`auto`、`tractor`、`smallfmt`、`largefmt`、`largecapacity`、`formsource`，或一个用于选择驱动程序特定进纸源的数值。

**`duplex`** 设置打印机的双面模式。可选值为 `off`、`short` 或 `long`，分别表示不双面打印、短边装订双面打印、长边装订双面打印。通用选项 `-duplex` 是 `duplex=long` 的同义词。若两个选项同时指定，`-printopt` 优先。

## 作者

pdftocairo 软件及文档版权归 Glyph & Cog, LLC（1996–2004）与 The Poppler Developers（2005–2011）所有。

## 参见

`pdfdetach(1)`、`pdffonts(1)`、`pdfimages(1)`、`pdfinfo(1)`、`pdftohtml(1)`、`pdftoppm(1)`、`pdftops(1)`、`pdftotext(1)`、`pdfseparate(1)`、`pdfsig(1)`、`pdfunite(1)`

---

## 附：常用示例（译者补充）

```bat
:: 逐页转 300 DPI 的 PNG，输出为 page-001.png、page-002.png …
pdftocairo -png -r 300 "input.pdf" "page"

:: 只转第 3–7 页，转成 JPEG 并控制质量
pdftocairo -jpeg -r 200 -jpegopt quality=85 -f 3 -l 7 "input.pdf" "page"

:: 长边统一缩放到 1600 像素，适合做网页预览图
pdftocairo -png -scale-to 1600 "input.pdf" "preview"

:: 转成矢量 SVG，文字与线条可无损缩放
pdftocairo -svg "input.pdf" "out.svg"

:: 只生成奇数页的灰度 TIFF
pdftocairo -tiff -gray -o "input.pdf" "page"
```

> 注意：`-print` 属于打印专用选项，与图像/矢量输出互斥；图像格式下输出文件名的页码后缀由程序自动添加，无需在 `output-file` 里再写占位符。