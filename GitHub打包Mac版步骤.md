# 用 GitHub Actions 在云端 Mac 上打包（具体操作）

按下面步骤做，即可在**没有 Mac** 的情况下得到 Mac 版可执行文件。

---

## 一、准备 GitHub 仓库

### 1. 注册 / 登录 GitHub

- 打开：https://github.com  
- 没有账号就点 **Sign up** 注册，有就 **Sign in** 登录。

### 2. 新建一个仓库（Repository）

- 登录后，右上角点 **“+”** → **New repository**。
- **Repository name**：随便起，例如 `sales-ledger-app`。
- **Public** 选上即可。
- **不要**勾选 “Add a README file”（避免和本地项目冲突）。
- 点 **Create repository**。
- 创建好后，记下页面上显示的仓库地址，形如：  
  `https://github.com/你的用户名/sales-ledger-app.git`

---

## 二、把本地项目推送到 GitHub

在 **Windows** 上操作，用 **PowerShell** 或 **CMD**，进入你的项目目录。

### 1. 进入项目目录

```bat
cd /d D:\实践
```

### 2. 若从未用过 Git，先初始化并提交

如果当前文件夹**还没有** Git 仓库（没有 `.git` 文件夹），执行：

```bat
git init
git add .
git commit -m "first commit"
```

如果**已经有** `.git`（例如之前就 init 过），只需确保改动已提交：

```bat
git add .
git commit -m "add mac build workflow"
```

### 3. 关联远程仓库并推送

把下面命令里的 `你的用户名` 和 `sales-ledger-app` 换成你实际的 **GitHub 用户名** 和 **仓库名**：

```bat
git remote add origin https://github.com/你的用户名/sales-ledger-app.git
git branch -M main
git push -u origin main
```

- 第一次推送会弹出浏览器或窗口让你**登录 GitHub**，按提示完成即可。
- 若提示输入密码，现在 GitHub 已不支持账号密码，需用 **Personal Access Token**：  
  GitHub 网页 → **Settings** → **Developer settings** → **Personal access tokens** → 生成一个 token，用这个 token 当密码填进去。

---

## 三、在 GitHub 上触发 Mac 打包

### 1. 打开仓库的 Actions 页面

- 在浏览器里打开你的仓库，例如：  
  `https://github.com/你的用户名/sales-ledger-app`
- 点击顶部导航栏里的 **Actions**。

### 2. 选择并运行工作流

- 左侧列表里找到 **“Build macOS app”**，点一下。
- 右侧会出现 **“Run workflow”** 按钮（以及一个下拉框，分支选 **main** 即可）。
- 点击 **Run workflow**，再在弹窗里点一次 **Run workflow**。

### 3. 等待运行完成

- 页面会出现一条 **黄色圆点** 的运行记录，表示正在跑。
- 等 3～8 分钟左右，圆点变成**绿色勾**即表示成功；若变成红色叉，点进去可看报错信息。

---

## 四、下载 Mac 可执行文件

### 1. 打开本次运行

- 在 Actions 页面，点那条**已经成功（绿色勾）**的运行记录。

### 2. 下载构建产物（Artifact）

- 页面往下拉，在 **Artifacts** 区域会看到 **sales_ledger_app-macos**。
- 点击 **sales_ledger_app-macos**，浏览器会下载一个 zip 包。

### 3. 解压并使用

- 解压 zip，里面有一个文件：**sales_ledger_app**（没有 `.exe` 后缀）。
- 把这个文件发给用 **Mac** 的人。
- 在 Mac 上打开 **终端**，进入该文件所在目录，执行：

```bash
chmod +x sales_ledger_app
./sales_ledger_app
```

- 终端里会显示类似：`Local URL: http://localhost:8501`，用浏览器打开这个地址即可使用应用。

---

## 常见问题

| 情况 | 处理 |
|------|------|
| 推送时提示 “failed to push” / 认证失败 | 用 **Personal Access Token** 当密码，不要用登录密码。 |
| Actions 里没有 “Build macOS app” | 确认 `.github/workflows/build-mac.yml` 已提交并推送到 GitHub。 |
| 构建失败（红叉） | 点进该次运行 → 点 **build** 任务 → 查看红色报错步骤的日志，检查是否缺文件（如 `logo.jpg`、`app1.py`）。 |
| 没有 “Artifacts” | 只有构建**成功**时才会出现；若失败，先按上面修错再重新 Run workflow。 |

---

**总结**：把项目推到 GitHub → 打开 Actions → 运行 “Build macOS app” → 在 Artifacts 里下载 **sales_ledger_app-macos**，解压得到 Mac 可执行文件。
