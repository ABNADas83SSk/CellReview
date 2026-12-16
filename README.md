# CellReview

[Open CellReview](https://abnadas83ssk.github.io/CellReview/) · [Local preprocessing script](prepare.py)

Review individual root cells and quantify inner/outer polarity on shared transverse walls. The interactive application runs locally in a browser. No experimental image is distributed with the application.

## 引用 / Please cite

- Original Fiji/Jython implementation of the PI calculation by **totti0223 (Yosuke Toda)**, [Polarity_Index_Calculator](https://github.com/totti0223/polarity_index_calculator), [pm_index.py](https://github.com/totti0223/polarity_index_calculator/blob/HEAD/pm_index.py).
- Yoshinari A, Toda Y, Takano J (2021). GNOM-dependent endocytosis maintains polar localisation of the borate exporter BOR1 in Arabidopsis. *Biology of the Cell* 113, 264–269. [doi:10.1111/boc.202000106](https://doi.org/10.1111/boc.202000106).
- Method reference: Yoshinari A, Takano J (2020). Analysis of Endocytosis and Intracellular Trafficking of Boric Acid/Borate Transport Proteins in Arabidopsis. *Methods in Molecular Biology* 2177, 1–13. [doi:10.1007/978-1-0716-0767-1_1](https://doi.org/10.1007/978-1-0716-0767-1_1).

CellReview independently implements the line-profile ratio in JavaScript. Automatic wall detection, intersection estimates, scoring and the selection cart are extensions. Pixel interpolation and endpoint sampling may differ from Fiji.

## 使い方

1. 合成デモ、画像を内蔵した旧版のCell Review HTML、または下記の解析データを開きます。画像や測定値はサーバーに送信されません。
2. 細胞の採否を確認します。点数は輪郭の再現性、連続性、コントラストに基づく目安です。正解確率ではありません。
3. 「自動 PI」から「自動作成」を選びます。In は根軸側、Out は外側です。向きと両端の交点を目視確認し、必要に応じて反転またはドラッグで修正します。
4. Shift＋クリックでカートに追加・解除します。カート CSV には選択した線の値と生プロファイルが入ります。判定保存の JSON は対応する画像データを開いてから「再開」で読み込みます。

## Preparing a new dataset

Use two registered 1024 × 1024 grayscale 8-bit single-plane TIFF images of one approximately vertical root, with square pixels. Export the membrane marker and measurement channel separately from microscopy software. Preserve identical scaling across samples. Supply pixel size in micrometres.

```sh
python -m pip install numpy scipy scikit-image pandas pillow
python prepare.py membrane.tif signal.tif 0.312 sample.cell.json
```

Open the resulting file locally in the app. It contains image pixels and measurements. Keep it private. Save decisions before switching datasets. The repository contains no patient or experiment data. CZI input requires conversion to TIFF first.

**Interpretation.** Each shared wall is counted once. The 3 px default profile includes both endpoints. Sum the first floor(N/2) samples and divide by the sum of the remainder. Zero denominator gives NA. Uncorrected intensities may be unreliable at low signal. The cell-interior region can include vacuoles and nuclei. Check every inferred axis and junction, particularly in curved roots, uneven staining or low contrast. This is exploratory research software.
