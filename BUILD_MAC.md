# 在 macOS 上打包（苹果格式）

**重要**：无法在 Windows 上打出 Mac 版，必须在 Mac 环境（本机或云端）执行打包。

---

## 没有 Mac 时：用 GitHub 免费 Mac 打包（推荐）

1. **注册 GitHub**（若还没有）： https://github.com  
2. **新建一个仓库**，把本项目整个推上去（含 `.github/workflows/build-mac.yml`、`app1.py`、`run_app1.py`、`logo.jpg`、`requirements.txt` 等）。
3. 打开仓库页面 → 顶部 **Actions** → 左侧选 **"Build macOS app"** → 右侧 **Run workflow** → **Run workflow**。
4. 等几分钟跑完后，同一页会出现 **"sales_ledger_app-macos"** 的 Artifact，点进去**下载**即可得到 Mac 可执行文件 `sales_ledger_app`（无后缀）。
5. 把下载的文件发给用 Mac 的人，在终端执行 `chmod +x sales_ledger_app` 后运行 `./sales_ledger_app`，用浏览器打开终端里显示的 Local URL 即可使用。

---

## 有 Mac 时：在本机打包

### 1. 准备环境（在 Mac 上）

```bash
cd /path/to/实践   # 把项目拷到 Mac 后的目录

# 建议使用虚拟环境
python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
pip install pyinstaller
```

### 2. 执行打包

```bash
chmod +x build_app1.sh
./build_app1.sh
```

### 3. 运行应用

打包完成后，在终端执行：

```bash
./dist/sales_ledger_app
```

终端会输出类似 `Local URL: http://localhost:8501`，用浏览器打开该地址即可。

### 4. 可选：做成双击打开的 .app

若希望像普通 Mac 应用一样双击打开，可把 `dist/sales_ledger_app` 放进一个 .app 包里（需在 Mac 上手动创建或写脚本），或使用 [py2app](https://py2app.readthedocs.io/) 等工具生成 .app。当前脚本生成的是**命令行可执行文件**，从终端运行后浏览器会自动打开页面。
