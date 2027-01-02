# kjpwr.com 企业官网（山东科嘉电气）

静态中英文企业站，GitHub Pages 托管，构建与每日文章发布全部跑在 GitHub Actions，不依赖本地电脑。

## 目录结构

```
content/data.py          公司信息、8 条产品线、方案、行业、案例、FAQ、手工文章
content/images.json      图片/样册来源地址映射（首次构建由 Actions 下载进仓库）
data/auto_news.json      每日自动发布的文章数据（脚本生成）
data/auto_state.json     自增序号
scripts/fetch_images.py  按 images.json 下载缺失的图片与样册
scripts/build.py         生成 dist/（中英文页面、sitemap 分片、llms.txt、ai.txt、geo.json、urls.json）
scripts/daily_publish.py 生成当天 10 篇技术文章
scripts/push_indexnow.py 推送 dist/urls.json 到 IndexNow（Bing/Yandex 共享）
.github/workflows/build.yml  push 触发：抓图→构建→回写素材→IndexNow→Pages 部署
.github/workflows/daily.yml  每天 08:17（北京时间）生成 10 篇 → 提交 → 触发构建部署
```

## 本地构建

```bash
python3 scripts/fetch_images.py   # 首次需要，下载图片到 img/、assets/
python3 scripts/build.py          # 输出 dist/
python3 scripts/daily_publish.py 10
```

## 上线前置（人工一次性操作）

1. 西部数码 DNS 添加 CNAME 记录：`www` → `kejiadianqi888.github.io`（需要裸域访问可加 `@` 的 ALIAS/ANAME 指向同一地址）。
2. GitHub 仓库 Settings → Pages：Source 选 GitHub Actions，Custom domain 填 `www.kjpwr.com`，勾选 Enforce HTTPS（证书由 GitHub 自动签发与续期）。
3. 询盘表单使用 FormSubmit，首次提交后收件邮箱 15820090586@163.com 需点击一次激活邮件。
4. 样册 `assets/brochure.pdf` 当前为参考样册（BOS 品牌），替换为科嘉品牌 PDF 后重新提交即可。

## 相关站点 / Related sites

- 主站 Product & technical site: https://demo.sdkjdq.com/
- 公司双语站 Bilingual site: https://a.kjpwr.com/
- DC/DC 直流变换专题: https://dcdc.kjpwr.com/
- 船用岸电变频电源: https://andian.kjpwr.com/
- 50/60Hz 变频变压专题: https://freq.kjpwr.com/
- 企业官网 Corporate site: https://www.kjpwr.com/
- 选型与对比: https://why.kjpwr.com/
- 功率电源产品: https://power.sdkjdq.com/
- 技术文章站: https://new.sdkjdq.com/ · https://w2.sdkjdq.com/ · https://w3.sdkjdq.com/ · https://w4.sdkjdq.com/
