# 52秒の短編アニメを、2つの言語で仕上げる

日本語 · [English](README.en.md) · [制作記録と絵コンテ / 中文](PRODUCTION.md)

[日本語字幕で見る](https://fengmc2001.github.io/ai-video-workflow/play.html)　｜　[中国語のオリジナル版](https://fengmc2001.github.io/ai-video-workflow/#film)　｜　[超解像の前後を比べる](https://fengmc2001.github.io/ai-video-workflow/#comparison)

[![放課後の帰り道で話す3人の友だち](assets/showcase/film-preview.gif)](https://fengmc2001.github.io/ai-video-workflow/play.html)

「毎日、自転車こぐのって疲れるなあ。」帰り道のひと言から、友だち3人の話が弾みます。

中国語版を仕上げてから、映像を切り直さずに英語の台詞を入れました。声を替えても、話し手が交代する間や、相手の反応を待つ時間は残したかったからです。字幕付きの再生ページでは、台詞を選ぶとその位置から英語の音声が流れます。

## 自分で実装した部分

- **台本とカットの照合**　[Python のチェック処理](src/aivideo_workflow/project.py)で、台詞を別の登場人物に割り当てた場合や、参照素材が欠けている場合に生成前に気付けるようにしました。
- **短い区間の音声差し替え**　[音声の編集処理](src/aivideo_workflow/media.py)は、指定した区間だけを差し替えます。サンプル単位のテストで前後の音声を確認します。
- **字幕と再生位置の同期**　[英語の台本](examples/traffic-safety/dialogue.en.json)にある8本の台詞に [日本語訳](examples/traffic-safety/subtitles.ja.json)を対応付けました。[WebVTT 出力](src/aivideo_workflow/captions.py)では、訳の欠落、時刻の重なり、映像の長さを超える字幕を検出します。

映像と中国語の音声は Dreamina で生成しました。公開した本編は 1920 × 1080、60 fps、3,128 フレームです。字幕ページでは先に軽い 540p 版を読み込み、1080p に切り替えられます。日本語は字幕のみです。

## 手元で動かす

Python 3.10 以降と FFmpeg を使います。下の例は同梱の素材で動きます。生成サービスには接続しません。

```sh
python3 -m pip install -e .
aivideo check examples/traffic-safety/project.json
aivideo captions examples/traffic-safety/dialogue.en.json \
  --duration 52.133 --translation examples/traffic-safety/subtitles.ja.json \
  --output workspaces/demo.ja.vtt
aivideo inspect assets/demo-english-preview.mp4 --fps 30 --frames --decode
python3 -m unittest discover -s tests -v
```

字幕は新しいファイルに書き出します。再実行時は別の出力名を指定してください。上の `inspect` では 540p 版の全1,564フレームをデコードし、時刻を検証します。超解像の結合テストには別途モデルの重みが必要です。

[絵コンテと制作工程](PRODUCTION.md) · [英語吹き替え](docs/07-english-dub.md) · [コードのライセンス](LICENSE) · [映像と音声の利用条件](ASSETS_LICENSE.md)
