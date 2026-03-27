# 小米手環心跳監測器 (Mi Band Heart Rate Monitor) ⌚️❤️

一個為直播主設計的專業、輕量化小米手環心跳監測工具。支援從小米手環 5 到最新 10 代的所有型號。

---

## ✨ 功能亮點
- **專業終端介面 (TUI)**：低資源佔用，具備愛心跳動動畫。
- **OBS 完美橋接**：內建 HTTP 伺服器，OBS 可直接讀取即時數據。
- **極簡橫向 UI**：專為 OBS 設計的「愛心+數字」橫式去背介面。
- **穩定連線**：基於 Python Bleak 庫，連線精準且具備偵錯診斷功能。

---

## 🚀 快速開始

### 1. 下載程式
請至 [Releases 頁面](https://github.com/fengnai555/miband-hr-python-/releases) 下載最新的 `MiBandHR_Pro.exe`。

### 2. 手環設定 (關鍵！)
為了讓電腦能找到手環，您必須在手機 App 中開啟分享模式：
- **小米運動健康 (Mi Fitness)** / **Zepp Life**：
  進入 `裝置設定` -> `健康監測/心率` -> 開啟 **「心率分享」** 或 **「藍牙廣播」**。

### 3. 使用方式
1. 執行 `MiBandHR_Pro.exe`。
2. 看到黑色視窗顯示「已連線」即可。
3. 在 OBS 中新增 **「瀏覽器 (Browser)」** 來源。
4. URL 填入：`http://localhost:8888/`。

---

## 🛠️ 開發環境
- **語言**：Python 3.13+
- **依賴管理**：[uv](https://github.com/astral-sh/uv)
- **通訊庫**：bleak
- **UI 庫**：rich, aiohttp

---

## 📂 檔案清單
- `cli.py`: 專業終端版核心邏輯。
- `ui.html`: 極簡橫式 OBS 顯示頁面。
- `release.py`: GitHub 自動發布腳本。

---

## 📄 授權
本專案採用 MIT 授權。祝您直播順利！🚀
