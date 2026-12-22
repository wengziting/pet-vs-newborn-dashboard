# 毛孩比小孩多？台灣寵物登記與新生兒出生趨勢分析（PWA）

小專題資料儀表板：比較 2015–2025 年台灣犬貓新登記數與新生兒出生數，
打包成可安裝、可離線使用的 PWA，並以 GitHub 做版本管理。

- **固定連結（GitHub Pages）**：https://wengziting.github.io/pet-vs-newborn-dashboard/
- **主要發現**：犬貓新登記 2018 年首次超過新生兒；2023 年起光是貓就超過；
  2025 年比值 2.38 倍，且 22 縣市全部大於 1（金門 1.92，第 16 名）。
- **四象限圖（2025）**：X 軸粗出生率、Y 軸每千人犬貓新登記數、泡泡大小為
  年中人口，分辨「真的愛養」與「單純少子化」。花蓮、臺東每千人登記約為
  平均兩倍；基隆高比值主要來自全台最低的粗出生率；金門屬單純少子化格。
- **資料來源**：農業部寵物登記管理資訊網公開查詢（登記數 A，2026-12-22 查詢）；
  內政部戶政司出生登記統計；縣市人口為戶政司開放資料 API ODRP014
  （2025 年中與年底，村里人口依縣市加總）。

## 安裝成 App

用手機或電腦瀏覽器打開固定連結：

- Android / Chrome：選單 →「安裝應用程式」或「加到主畫面」
- iPhone / Safari：分享 →「加入主畫面」

## 檔案結構

| 檔案 | 說明 |
| --- | --- |
| `index.html` | 儀表板本體（資料內嵌，單檔） |
| `manifest.webmanifest` | PWA 名稱、圖示、顯示方式 |
| `sw.js` | Service worker：離線快取，改版時調高 `CACHE_VERSION` |
| `icon.svg` | 圖示設計稿 |
| `data/` | 原始與衍生資料 CSV |
| `scripts/analysis.py` | 歷年趨勢分析與圖表 |
| `scripts/county_ranking.py` | 2025 縣市排名分析與圖表 |
| `scripts/fetch_county_population.py` | 抓 2025 縣市人口並產生四象限資料 |
| `scripts/build_data.py` | 把歷年與四象限資料注入 `index.html` |
| `scripts/make_icons.py` | 產生 PNG 圖示（部署時由 Actions 執行） |
| `.github/workflows/pages.yml` | push 到 `main` 後自動產生圖示並部署 Pages |

## 本機預覽

```bash
python3 -m http.server 8000
# 打開 http://localhost:8000
```

## 更新資料

1. 更新 `data/` 的 CSV，跑 `scripts/` 兩支分析確認數字。
2. 把新數字同步進 `index.html` 的資料陣列。
3. 把 `sw.js` 的 `CACHE_VERSION` 往上加一版。
4. commit 並 push 到 `main`，GitHub Actions 自動部署，固定連結不變。
