# Tin's Darkroom 暗房

![Tin's Darkroom](logo/preview-darkroom.png)

依顏色排列的底片照片網站：https://film.wutingy.com

照片不依年份分類，而是分成橘黃、粉紫、藍、綠、淺色、黑白六組，也可以用內容篩選，例如水、霧、夕陽、動物。

## 怎麼做的

- 網站是一個靜態 HTML 檔，沒有使用框架。版面和互動都在 `flow.template.html`。
- `export.py` 把原始照片輸出成兩種尺寸的 WebP。
- `build_site.py` 決定每張照片的顏色、分類和順序，產生 `site/index.html`。
- `overrides.json` 放手動調整：改顏色、撤下、加入、標題。
- 內容分類使用 macOS 內建的 Vision（`data/tag.swift`），在本機執行。
- 網站放在 Cloudflare Pages。

這個 repo 不包含照片和原始檔案清單，所以沒辦法直接重建整個網站。

## 版權

照片的著作權屬於作者，未經同意請勿使用。
