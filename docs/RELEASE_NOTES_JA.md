# OLM for Mac リリースノート

2026年12月版（v1.1.0）

[English](RELEASE_NOTES_EN.md)

Windows版のAfter Effectsプラグイン「OLM Tools」をMacに移植した非公式版です。Apple SiliconとIntelの両方で動作するUniversalバイナリで、macOS 11以降に対応しています。

## v1.0.0からの変更

2026年11月12日のOLM Toolsの更新で追加された、OLM Anti Anti AliasとOLM UV Mapの2本を加えました。

- OLM Anti Anti Alias：画像のアンチエイリアスを取り除き、指定した色や自動で見つけた色だけの画像に戻します。パレットを操作する3つのボタンがあります。
- OLM UV Map：UVを書き込んだレイヤーをもとに、別のレイヤーのテクスチャを貼り込みます。補間方法はNearest Neighbor、Bilinear、Trilinearから選べます。

この2本はRust版から先に配布するものです。ほかの10本はv1.0.0とまったく同じファイルで、11月12日の更新より前の版をもとにしています。

## 同梱プラグイン

ColorKeep、OLMBlur、OLMColorKey、OLMDirectionalBlur、OLMDistanceGradation、OLMKiraKira、OLMRadialBlur、OLMSmoother、OLMSmoother2、OLMToonDilate、OLM Anti Anti Alias、OLM UV Mapの12本です。

OLMSmootherは8／16 bpc、その他の11本は8／16／32 bpcに対応しています。

## 追加した2本の検証

元のWindows版プラグインと出力を1ビット単位で比較しています。詳しくは[検証の方法と結果](BETA_SUPPORT.md)をご覧ください。

- エミュレーターで動かした元のプラグインと、8／16／32 bpcのそれぞれ206件を比べ、すべて一致しました。
- MacのAfter Effects 2026（Apple Silicon）で54件を実際に書き出し、すべて元のプラグインの計算結果と一致しました。保存したプロジェクトを開き直しても、設定値はすべて同じでした。
- Anti Anti Aliasのパレットを操作する3つのボタンは、仕様どおりに動き、取り消しとやり直しもできることを確かめました。
- IntelのMac、ドラフト画質、Windows版After Effectsとの比較は、まだ確認していません。

## 制限とインストール

GPUレンダーには対応していません。その他の制限は[既知の制限](../KNOWN_LIMITATIONS.md)にまとめています。

インストールの手順は[インストールガイド](INSTALL_JA.md)をご覧ください。AppleのDeveloper ID署名と公証を受けていないため、Gatekeeperへの対処方法もそちらに記載しています。v1.0.0を入れている場合は、新しい2本を追加するだけで使えます（ほかの10本はv1.0.0と同じなので、上書きしても問題ありません）。

## ライセンス

元のOLMプラグインのライセンス（OLM DigitalによるApache License 2.0）を継承しています。本文は[LICENSE](../LICENSE)にあります。追加した2本に含まれるほかのソフトウェアのライセンスは、配布ZIPファイル内のTHIRD_PARTY_NOTICES.txtとUCRTMATH-NOTICEにあります。これは非公式の移植であり、OLM Digitalとは関係がなく、許可や承認は受けていません。
