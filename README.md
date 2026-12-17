# Lateral Polarity Index Calculator (LPIC)

[Open LPIC](https://abnadas83ssk.github.io/CellReview/) · [Local preprocessing script](prepare.py)

Review individual root cells and quantify inner/outer polarity on shared transverse walls. The interactive application runs locally in a browser. The included demo uses an anonymized Arabidopsis root confocal image, rotated 90° counterclockwise with no interpolation. It contains lossless image planes, spatial calibration and derived measurements. The original file and identifying metadata are omitted.

## 引用 / Please cite

- Original Fiji/Jython implementation of the PI calculation by **totti0223 (Yosuke Toda)**, [Polarity_Index_Calculator](https://github.com/totti0223/polarity_index_calculator), [pm_index.py](https://github.com/totti0223/polarity_index_calculator/blob/HEAD/pm_index.py).
- Yoshinari A, Toda Y, Takano J (2021). GNOM-dependent endocytosis maintains polar localisation of the borate exporter BOR1 in Arabidopsis. *Biology of the Cell* 113, 264–269. [doi:10.1111/boc.202000106](https://doi.org/10.1111/boc.202000106).
- Method reference: Yoshinari A, Takano J (2020). Analysis of Endocytosis and Intracellular Trafficking of Boric Acid/Borate Transport Proteins in Arabidopsis. *Methods in Molecular Biology* 2177, 1–13. [doi:10.1007/978-1-0716-0767-1_1](https://doi.org/10.1007/978-1-0716-0767-1_1).

LPIC independently implements the line-profile ratio in JavaScript. Automatic wall detection, intersection estimates, scoring and the selection cart are extensions. Pixel interpolation and endpoint sampling may differ from Fiji.

## 使い方

1. 一覧から画像を選び、膜マーカー、測定チャンネル、画素サイズを確認します。実画像デモ、画像を内蔵した旧版のCell Review HTML、または下記の解析データを開きます。画像や測定値はサーバーに送信されません。
2. 細胞の採否を確認します。点数は輪郭の再現性、連続性、コントラストに基づく目安です。正解確率ではありません。
3. 「自動 PI」から「自動作成」を選びます。In は根軸側、Out は外側です。向きと両端の交点を目視確認し、必要に応じて反転またはドラッグで修正します。
4. Shift＋クリックでカートに追加・解除します。カート CSV には選択した線の値と生プロファイルが入ります。判定保存の JSON は対応する画像データを開いてから「再開」で読み込みます。

## 細胞膜リファレンス / PM reference

- あり　膜マーカーを輪郭検出に使い、別チャンネルでPIを測定します。
- なし　1チャンネルのCZIやLIF、または複数チャンネルから選択した測定信号だけで輪郭と交点を推定します。単一チャンネルの場合は自動で「なし」になります。輪郭や根軸を推定できない場合には手動で測定線を引けます。デモと旧版データも「なし」では測定信号から再解析します。

Using one channel for both segmentation and measurement can preferentially select bright membranes. Verify the detected boundaries, missing walls and line direction. PI uses the original pixel values. Review data are independent for the two modes. The PM_reference column identifies the mode in CSV files.

## 番号付きROI画像の保存

「ROI画像を保存」で細胞IDまたはPI測定線を選び、全件または採用分（PIではカート）のみをPNGに保存します。画面の拡大位置に関係なく全視野が出力されます。黄色のラベルと画像下部の一覧が採用番号です。測定線の丸がIn、矢印がOutです。画像名は非表示にできます。

「対応CSV」で同時点の表を保存できます。細胞はID、測定線はROI_Noで照合してください。測定線を削除すると後続番号が変わるため、編集後は画像とCSVの両方を保存し直してください。表示輝度を調整した記録用PNGです。定量には元画像を使用してください。

## 画像ライブラリー / Image library

「LIF・CZI・解析データを開く」から複数のファイルを選びます。LIFはシリーズごと、CZIはシーンごとに、サムネイル・画像サイズ・チャンネル数・Z面数・時点数を表示します。ファイル名やシリーズ名で検索できます。

1. サムネイルまたは「解析 →」をクリックします。
2. 膜マーカー、測定対象、Z面、時点、画素サイズを確認して「解析開始」を選びます。
3. 「← 画像一覧」で次の画像に切り替えます。カート・判定は画像と解析条件ごとに区別されます。別のブラウザに移す場合は「判定を保存」でJSONを書き出してください。

The library holds local file references until the tab is closed or reloaded. Reopen the same files and select the same plane and channels to resume browser-local review data, subject to browser storage limits. Preview brightness is adjusted independently of measurements. Previews combine up to three channels at the first time point and middle Z plane.

## Leica LIF

LPIC reads standard uncompressed Leica LIF versions 1 and 2 directly using the XML dimension and channel strides. XY images may contain Z and T axes. The reader loads selected planes from local file slices. For analysis, use one or more integer grayscale channels (8-bit or 9–16-bit stored in 16 bits), square pixels and a vertically oriented root. Each plane must be 32–8192 pixels per side and at most 4,194,304 pixels. RGB, tiled mosaics, unsupported dimensions, bit-packed data, compressed data and separate LOF / XLEF files are outside this reader's scope.

## Direct CZI import

Open a .czi file and select the membrane and signal channels. Confirm the pixel scale and select one scene, time point and Z plane when applicable. LPIC uses the original pixel values for measurements. The membrane reference, or the measurement channel when no reference is available, is used to estimate cell outlines, the root axis and transverse walls. Files stay on your computer.

Supported input is uncompressed Gray8 or Gray16, one or more registered channels, one full-resolution tile per plane, square pixels, 32–8192 pixels per side, up to 4,194,304 pixels per plane and 1 GiB per file. Compressed and mosaic CZI files are unsupported. Use TIFF conversion below for unsupported layouts. The browser implementation of Gaussian filtering, minima detection and watershed can differ from the Python pipeline. Check the segmentation and ROI orientation before interpretation.

## Preparing a new dataset

Use two registered 1024 × 1024 grayscale 8-bit single-plane TIFF images of one approximately vertical root, with square pixels. Export the membrane marker and measurement channel separately from microscopy software. Preserve identical scaling across samples. Supply pixel size in micrometres.

```sh
python -m pip install numpy scipy scikit-image pandas pillow
python prepare.py membrane.tif signal.tif 0.312 sample.cell.json
```

Open the resulting file locally in the app. It contains image pixels and measurements. Keep it private. Save decisions before switching datasets. The repository contains no patient or experiment data. 対応するCZIファイルはこの作業が不要です。

**Interpretation.** Each shared wall is counted once. The 3 px default profile includes both endpoints. Sum the first floor(N/2) samples and divide by the sum of the remainder. Zero denominator gives NA. Uncorrected intensities may be unreliable at low signal. The cell-interior region can include vacuoles and nuclei. Check every inferred axis and junction, particularly in curved roots, uneven staining or low contrast. This is exploratory research software.
