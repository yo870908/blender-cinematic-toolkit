# Blender Cinematic Toolkit 0.1.0
Product lighting for Blender • 產品布光工具 • GPL-3.0-only

## Quick start
Extract the archive. In Preferences > Add-ons > Install from Disk choose cinematic_toolkit.py and enable it. Select one or more mesh objects in Object Mode. In the 3D viewport press N > Cinematic > Build / Update Studio. Use Rendered shading with scene lights. Adjust Power and run again.

One rig per scene. The softbox, strip and rim scale with the selected world bounds. Front is world −Y. Updates reset rig placement, size and energy. Exclude floors and backdrops. Existing lights remain active. No camera, material or render settings are changed.

## 操作方式
解壓縮後，在偏好設定的附加元件選單選 Install from Disk，指定 cinematic_toolkit.py 並啟用。物件模式下只選產品網格，排除地板和背景。游標移至 3D 視窗，按 N → Cinematic → 建立或更新燈組。使用渲染預覽並開啟場景燈光。調整亮度後再按一次按鈕。

每個場景共用一組柔光箱、條形燈及輪廓燈，依選取範圍縮放。正面朝世界 −Y。更新會重設燈組的位置、方向、尺寸和功率。原有燈光仍生效，相機、材質和渲染設定維持原樣。

## Test / 測試
Blender 4.3.2 background smoke test / 背景模式基本測試
`blender -b --factory-startup --python-exit-code 1 -P test_studio.py`
