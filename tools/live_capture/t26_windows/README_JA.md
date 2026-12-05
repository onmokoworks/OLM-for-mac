# T26 Noise Type 3 Windows / Mac 比較パッケージ

状態: **準備済み・AE未実行**。AEPは未生成。AEの排他利用を確認できないため、既存セッションに触れず構築用ExtendScriptを納品した。
`tools/build.jsx` は空の未保存プロジェクトから `type3_8bpc.aep`、`type3_16bpc.aep`、`type3_32bpc.aep` を作り、保存・再オープン・全エフェクト値の読戻しを検査する。既存AEPを上書きしない。

## 内容と実行

- 64×48、24fps、2秒、正方形ピクセル。各AEPに4コンポ。
- RadialBlur Zoom / DirectionalBlur、それぞれ別素材Noise Layerと入力と同じ素材の**別レイヤー**（自己参照ではない）。Noise Layerはレイヤー2で非表示、入力はレイヤー1。
- Noise Type=3、Noise Variation>0。全パラメーター（UI区切りを含む）は `manifest.json`。キー・式なし。素材は同梱PNGの決定的数式生成、Straightアルファ、ICC/gammaなし。
- 3深度 × 4コンポ × フレーム0/24 × 2回 = **48描画**。各回前にキャッシュを破棄する。

1. AEの利用権を確保し、Windowsの元AEXまたはMacの対象プラグインを使用する。AE/OS/architecture、実際にロードされた2バイナリのパス・SHA256、GPU設定、MFR設定を記録して `evidence/identity.json` に保存する。Windows AEXの期待hashはmanifest参照。別hashなら別実験として扱う。
2. AEの空の未保存プロジェクトで「ファイル → スクリプト → スクリプトファイルを実行」から `tools/build.jsx` を実行。3個のreopen証拠のexact=trueを確認する。JSON APIのない旧AEは対象外。
3. 生成した各深度のAEPを開き `tools/render.jsx` を実行。Software、Full/Best、MFR無効を要求する。作業用色空間なし、linearize/linear blendingなし。出力モジュールはT18と同じ `_HIDDEN X-Factor 8 Premul`、`_HIDDEN X-Factor 16 Premul`、`_HIDDEN X-Factor 32`。存在しなければ停止し、勝手な形式代替をしない。
4. 例外・クラッシュ・警告は全文を保存。RadialBlurがクラッシュする場合は同じセッションで他ケースを続けず、利用者が再起動した後にケースを分離して調査する。失敗も正当な結果。描画途中の記録はdoneがなく、参照画像として採用しない。
5. PNG8/PNG16/PSD32の実ヘッダー、チャンネル、全ファイル数を検査。Windows自身のrepeat1/2を最初に厳密比較する。不一致なら単一の決定的oracleは未成立。別プロセス起動後の再描画も別ディレクトリへ保存して比較する。
6. 同じAEPと素材をMacへ渡し、再リンク以外の値を変更せず同じ設定で描画。Windows/Macの出力を `python tools/compare_images.py windows_exports mac_exports --json comparison.json` で比較。終了0=保存サンプル全一致、2=差/欠落/非対応。依存はrequirements.txt。最大差/ULP、差ワード数、最初の不一致を保存する。

## oracleの境界

RadialBlurのSmart Type3はAEX内部で未初期化ポインターへ120バイトを書き込む。エミュレーターのゼロ画像やクラッシュをMacの正解にしない。Windows AE CPUの同一条件・同一バイナリによる反復結果が必要。安定して描画できても未定義動作が直った証明にはならない。
DirectionalBlurでは同じ欠陥を確認していない。明示Noise Layer worldの忠実なエミュレーターは局所的oracleとして引き続き候補であり、Windows AEとの一致を別途確認する。

PNG16は保存16bitコードの比較でありAE内部PF16への逆変換をしない。PSD32はfloatを保持するがT18でホスト色変換が観測されている。EXR HALFを32bpcの代用にしない。**保存画像一致を内部world一致に昇格しない**。内部bit-exactを閉じるにはWindows側の入力・Noise Layer・出力world（型、stride、矩形、時刻、全設定）を同時捕獲し、Mac `tools/live_capture/` のcaptureと比較する追加作業が必要。

## 任意のWindowsネイティブ診断

デバッガ利用時は `tools/radial_windbg.txt` のブレークポイントを対象AEXロード後に設定。各到達でログに保存し継続。アドレスは2025 AEXに限る。最初のコピー宛先、割当状態、例外の命令位置を採取し、emulatorのreported RIPと混同しない。ログにメモリ内容が含まれるため実験用プロジェクトだけを開く。
