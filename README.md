# BCT • Product Lighting Studio 0.3.0
GPL-3.0-only · Blender legacy add-on · Cycles

![Cycles comparison](BCT-Preview.png)

## 安裝與操作
1. 備份場景。如有舊燈組，先用舊版 Remove 或隱藏其集合（視窗與渲染）。停用並移除舊版外掛，重新啟動 Blender。
2. 偏好設定 → 附加元件 → Install from Disk，直接選 BCT-v0.3.0.zip 並啟用。不要用原始碼包安裝。
3. 用示範檔直接按 F12 或切到渲染預覽。自己的場景先選 Cycles，在物件模式只選產品網格，按 N → Cinematic → 建立 / 重新定位。預設從世界 −Y 看向原點。
4. 選 Metallic V2。反射設計 → 邊緣柔化控制兩軸漸層範圍，右側亮度控制橫向衰減。柔光箱的反射寬、長共同控制四片鏡面反射，與實際照明尺寸分開。板寬、板長則控制額外的漸層板和黑旗。黑旗會刻意產生深色反射。
5. 各燈位移以產品最長邊為 1，沿燈組局部軸移動。自轉繞燈面法線。色溫為近似值。背景按包圍盒最低點建立，會隨環繞角度轉動。
6. 切換風格會重設參數，包含背景。先展開個人預設，輸入名稱後儲存。同名覆寫，點名稱載入。預設只保留於當前場景，請儲存 .blend。
7. 移動產品、相機或切換引擎後重新定位。相機方向不逐幀追蹤。每個獨立場景一組，避免連結副本。請勿直接修改生成物件或材質。移除前先備份。已有燈光及世界設定會影響結果。極端位移或尺寸可能造成板子穿模。

## English
Remove old rigs and uninstall earlier versions first. Restart Blender. Install BCT-v0.3.0.zip from disk and enable it. For a source build, zip the blender_cinematic_toolkit folder including the enclosing directory. Use Cycles. Select only the product meshes in Object Mode. Open N → Cinematic → EN → Build / Refit. Front is −Y. Choose a look before fine tuning. Look changes reset controls including the backdrop. Save named presets in the current scene and save the blend file. Matching names overwrite.

Four area lights control illumination. In Cycles, Softboxes substitute feathered glossy cards for direct glossy highlights. Reflection width and length adjust these cards together. The additional gradient and flag share separate width and length controls. Local offsets use the longest bounding dimension as one unit. Kelvin conversion is approximate. Refit after subject, camera or engine changes. Camera alignment is sampled on update only. Avoid linked scenes, direct edits to generated data and extreme card offsets.

## Tests
Blender 4.3.2 in background mode. Run from the project root in a disposable process. Preview scripts write to /tmp on Linux.

- `blender -b --factory-startup --python-exit-code 1 -P smoke.py`
- `blender -b --factory-startup --python-exit-code 1 -P product_test.py`
