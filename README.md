# 电气创新协会网站 · 维护手册

> 面向网页修改初学者：目标只是**更新网页展示内容**，不改动页面样式、布局与 JS 逻辑。
> ⚠️ 改之前先备份：把整个文件夹复制一份存着，改坏了直接还原。

## 目录结构

```
BHU_EIA/
├── index.html            首页（门户，固定文案写在这里）
├── GuanYuXieHui.html     关于协会（简介、平台、师资、沿革）
├── notice.html           公告动态（读 notices.json 渲染）
├── 1.html                发展成果（读 projects.json 渲染）
├── categories.html       全站导航（读 categories.json 渲染）
├── siemens.html          西门子杯备赛指南 + 内置 PDF 阅读器
├── contact.html          联系我们
├── notices.json          ★ 公告数据源
├── projects.json         ★ 项目成果数据源
├── categories.json       ★ 导航分类数据源
├── images/               所有图片资源
├── DOC/1.pdf             实训手册（siemens.html 内嵌）
├── FenLei/speedtest.html 节点连通性测试（工具页，非协会内容）
└── tools/check_site.py   自检脚本：检查死链、缺图、数据格式
```

## 文件总览与修改方式

| 文件 | 作用 | 怎么改 |
|------|------|--------|
| `index.html` | 首页 | 直接改 HTML 文字，别动 `<style>` / `<script>` |
| `GuanYuXieHui.html` | 关于协会 | 直接改 HTML 文字，别动 `<style>` / `<script>` |
| `notice.html` | 公告页 | **不要改**，公告内容统一维护 `notices.json` |
| `notices.json` | 公告数据 | 增删改公告只动这个文件 |
| `1.html` | 成果页 | **不要改**，项目内容统一维护 `projects.json` |
| `projects.json` | 项目数据 | 增删改项目只动这个文件 |
| `categories.html` | 导航页 | **不要改**，入口统一维护 `categories.json` |
| `categories.json` | 分类数据 | 新增入口只动这个文件 |
| `siemens.html` | 西门子专项 | 改赛项介绍文字；PDF 在 `DOC/1.pdf` |
| `contact.html` | 联系我们 | 改邮箱时注意同步改页面里两处脚本 |
| `images/` | 图片文件夹 | 新图放这里，**文件名别用中文和空格** |

## 工具推荐

1. 编辑器：VS Code，不要用系统记事本（中文易乱码）。
2. 本地预览：VS Code 装 Live Server 插件 → 右键 HTML → `Open with Live Server`。
   （直接双击打开会出现“读取不到 JSON”的提示，这是浏览器的安全限制，不是网页坏了。）
3. 编码统一 `UTF-8`（仓库已用 `.editorconfig` 约束，VS Code 会自动遵守）。

## 核心规则

- ✅ 更新公告 / 新增项目 / 新增导航入口：**只改 `.json`**
- ✅ 改首页、关于协会的大段固定文字：改对应 `.html`
- ❌ 不要动 `<style>`、`<script>` 里的代码，会造成布局错乱、功能失效
- ❌ 不要在 HTML 里写绝对网址引用本站页面（如 `https://qiufen223.github.io/BHU_EIA/notice.html`），一律用相对路径 `notice.html`，否则换域名、本地预览都会失效

---

## 1. 更新公告（notices.json）

`notice.html` 会自动读取并渲染，**按 `id` 里的数字降序排列**，所以新公告的编号要比旧的大。

```json
{
  "id": "p7",
  "isTop": false,
  "title": "2026年冬季集训安排",
  "desc": "一句话摘要，列表里显示两行，建议 60 字以内。",
  "date": "2026-12-25",
  "location": "陶德楼101实验室",
  "tag": "内部通知",
  "tagColor": "blue",
  "link": "siemens.html",
  "isExpired": false
}
```

| 字段 | 说明 |
|------|------|
| `id` | `p` + 数字，数字越大越靠前，**不要重复** |
| `isTop` | `true` 会作为唯一一张大卡片置顶（全表只建议设 1 个） |
| `date` | **必须是 `YYYY-MM-DD` 两位补零**，写 `2026-11-8` 会显示成“8” |
| `tagColor` | 只能是 `blue` / `green` / `orange` / `red` / `purple` |
| `link` | 站内写相对路径（`siemens.html`），外链写完整 `https://`，没有就写 `""` |
| `isExpired` | `true` 会打上“已失效”灰标，活动结束记得改 |

## 2. 新增项目成果（projects.json）

```json
{
  "id": "p10",
  "name": "项目名称",
  "description": "两三句话说明做了什么、面向什么场景。",
  "status": "已完成",
  "image": "pcba_detect.jpg",
  "link": "https://...",
  "achievements": [
    { "date": "2026-05", "text": "第二十三届山东省机电产品创新设计竞赛省级二等奖" }
  ]
}
```

- `status` 只能是 `已完成` / `进行中` / `概念阶段`（影响右上角标签颜色）。
- `achievements` 超过 5 条会自动折叠出“还有 N 项成果”按钮。
- **图片规则（最容易出错的地方）**：`image` 字段填的必须是 `images/` 里**真实存在**的文件名。字段可以整个删掉（会显示芯片图标占位），但只要填了名字，文件就必须在，否则打开控制台会看到 404、卡片也显示占位图。

> 以下 8 张图曾在 `projects.json` 里被引用但仓库中没有对应文件，相关字段已移除。
> 拍到实图后放进 `images/` 再把这些 `image` 字段加回去即可：
> `weld_detect.jpg`、`powder_machine.jpg`、`pcb_early.jpg`、`delta2022.jpg`、`lube_system.jpg`、`pcba_detect.jpg`、`cimc_base.jpg`、`training.jpg`

## 3. 新增导航入口（categories.json）

```json
{
  "title": "西门子专项",
  "desc": "西门子 PLC 编程与赛事相关内容。",
  "icon": "fa-network-wired",
  "img": "images/SIE.png",
  "link": "siemens.html",
  "color": "green"
}
```

- `link` 站内一律相对路径；`img` 与 `icon` 二选一（有 `img` 优先用图片，图裂了自动退回图标）。
- `color` 可选 `blue` / `green` / `purple` / `orange`。

## 4. 图片规范

- 文件名用小写英文 + 下划线，避免中文、空格、括号。
- 上传前压一下：照片控制在 **300KB 以内**，Logo 用 PNG 且不超过 100KB，尺寸够用就行（页面最大显示宽度约 1160px）。
- 现在 `images/` 里 `XC.png`（1.6MB）、`logo-ACD.png`、`githubimages.jpg` 没有被任何页面引用，属于历史遗留，可择机清理。

## 5. 改完自检（重要）

提交前在仓库根目录跑一次：

```powershell
python tools/check_site.py
```

它会检查：站内链接 / 图片文件是否存在、JSON 语法与字段、`tagColor` 是否有效、日期格式、id 是否重复、每页的 title / description / favicon。

输出 `0 个错误` 才能提交；有 `✗` 的按提示改。

## 6. 提交规范

```powershell
git add .
git commit -m "data: 新增2026冬季集训公告"
git push
```

提交信息统一用「类型: 说明」，方便以后回滚：

| 类型 | 用在 |
|------|------|
| `data:` | 只改 JSON 内容（公告、项目、分类） |
| `feat:` | 新增页面或功能 |
| `fix:` | 修 bug、修死链、修样式错位 |
| `style:` | 只调样式、配色，不改内容 |
| `docs:` | 只改 README 等文档 |

---

## 附：本地预览常见问题

| 现象 | 原因 | 解决 |
|------|------|------|
| 公告/项目页显示“加载失败” | 直接双击打开的 `file://` 页面无法 fetch JSON | 用 Live Server 或 `python -m http.server` |
| 图标全是空白方块 | CDN 被墙或网络抖动 | 换网络，或把 Font Awesome 换成本地文件 |
| 中文变乱码 | 文件被存成了 GBK | VS Code 右下角选 `UTF-8` 重新保存 |
| 手机上菜单点不开 | 缓存了旧版本 | 强制刷新 / 清缓存 |
