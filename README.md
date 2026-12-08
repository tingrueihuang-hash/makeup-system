# 補習班預約補課系統

Python 程式設計期末專題（第 A 組）：補習班的請假登記、教師授課紀錄、補課預約與名額控管、補課點名系統。
命令列文字選單介面，資料以 CSV 檔儲存，只使用 Python 標準函式庫。

## 執行方式
```bash
python main.py
```

## 檔案說明
| 檔案 | 說明 |
|---|---|
| main.py | 系統主選單，依登入身分進入行政或教師選單 |
| login.py | 登入、隱藏密碼輸入、帳號管理、修改／重設密碼 |
| administration.py | 行政端：學生管理、請假登記／取消、待補課清單、補課點名、歷史查詢 |
| booking.py | 補課預約：時段與名額、日期規則、顯示補課內容、取消預約 |
| teacher.py | 教師端：登記／查詢／修改授課紀錄、自動連結請假、查看請假進度 |
| data_manager.py | 所有 CSV 的讀寫、建立資料檔、舊格式轉換 |
| data/ | 6 個資料檔：users、students、courses、lessons、absences、bookings |
| 修改說明.txt | v3 版的修改紀錄 |
| tests/ | 測試程式（17 個測試案例）與測試結果 |

## 測試
```bash
cd tests
python test_v3.py
```
測試程式不修改原程式，每次都在暫存資料夾使用虛構資料執行。

## 組員
周琴恩、謝宜庭、黃亭叡、鍾艾倫
