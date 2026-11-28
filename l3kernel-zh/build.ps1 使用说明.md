# build.ps1 使用说明

`build.ps1` 是 LaTeX3 中文版文档（source3-zh.pdf）的编译脚本。作用是在 `l3kernel-zh` 目录里把中文源文件编译成 `source3-zh.pdf`。

编译流程：**xelatex 编译 3 遍 + makeindex 生成索引/变更列表**（多遍编译是为了让目录、交叉引用和索引页码稳定）。

## 前提条件

- 已安装 TeX Live 2026，且 `xelatex`、`makeindex` 在 PATH 中。
- 已安装 `l3doc`、`ctex` 宏包（TeX Live 默认自带）。

## 使用方法

### 方式一：文件管理器右键运行（无需记命令）

在 `C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\` 找到 `build.ps1`，右键 → "使用 PowerShell 运行"。

### 方式二：PowerShell 命令行

```powershell
cd C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh
powershell -ExecutionPolicy Bypass -File .\build.ps1
```

若报"禁止运行脚本"（ExecutionPolicy 限制），用上面带 `-ExecutionPolicy Bypass` 的写法，它只对本次运行生效。

## 运行过程与输出

| 步骤 | 内容 |
|---|---|
| pass 1 | xelatex 首遍编译（生成 .aux/.toc/.idx 等中间文件） |
| makeindex | 生成索引 `.ind` 和变更列表 `.gls` |
| pass 2 / pass 3 | 再编译两遍，稳定目录、页码、引用 |

结束时终端会打印：

- `elapsed: xxx s` —— 总耗时（完整文档三轮约 8–12 分钟）
- `source3-zh.pdf exists, size: ...` —— 确认 PDF 已生成

## 注意事项

1. **目录是硬编码的**（脚本中 `Set-Location ...\l3kernel-zh`），若移动了文件夹，需修改该行。
2. 若某一步失败，脚本只打 `WARN` 不中断，最终看 PDF 是否生成；出错时可查看同目录的 `source3-zh.log` 定位问题。
3. 修改了任何 `.dtx` 后**重新跑一遍完整脚本**即可，无需手动清理中间文件（xelatex 会自动覆盖）。
4. 想**快速预览改动效果**（不生成最终索引）时，可直接在目录里跑单遍：

   ```powershell
   xelatex -interaction=nonstopmode source3-zh.tex
   ```

   几秒就能出 PDF，但目录页码可能不准。
