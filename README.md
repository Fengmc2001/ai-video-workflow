# 52秒の短編アニメに英語の台詞を合わせる

日本語 · [English](README.en.md) · [中文简介](#中文简介) · [制作記録と絵コンテ / 中文](PRODUCTION.md)

[日本語字幕で見る](https://fengmc2001.github.io/ai-video-workflow/play.html)　｜　[中国語のオリジナル版](https://fengmc2001.github.io/ai-video-workflow/#film)　｜　[超解像処理の前後を比べる](https://fengmc2001.github.io/ai-video-workflow/#comparison)

[![放課後の帰り道で話す3人の友だち](assets/showcase/film-preview.gif)](https://fengmc2001.github.io/ai-video-workflow/play.html)

「毎日、自転車こぐのって疲れるなあ。」帰り道のひと言から、友だち3人の話が弾みます。

個人で制作した短編です。中国語版を仕上げたあと、映像はそのままにして英語の台詞を入れました。声を替えても、話し手が交代する間や、相手の反応を待つ時間は残したかったからです。字幕付きの再生ページでは、台詞を選ぶとその位置から英語の音声が流れます。

## 自分で実装した部分

- **台本とカットの照合**　[Python のチェック処理](src/aivideo_workflow/project.py)で、台詞の割り当て間違いや参照素材の不足に、生成前に気付けるようにしました。
- **短い区間の音声差し替え**　[音声の編集処理](src/aivideo_workflow/media.py)は、指定した区間だけを差し替えます。サンプル単位のテストで前後の音声を確認します。
- **字幕と再生位置の同期**　[英語の台本](examples/traffic-safety/dialogue.en.json)にある8本の台詞に [日本語訳](examples/traffic-safety/subtitles.ja.json)を対応付けました。[WebVTT 出力](src/aivideo_workflow/captions.py)では、訳の抜け、表示時間の重なり、映像の長さを超える字幕を検出します。

映像と中国語の音声は Dreamina で生成しました。公開した本編は1920 × 1080、60 fps、3,128フレームです。字幕ページでは先に軽い540p 版を読み込み、1080p に切り替えられます。日本語は字幕のみです。

## 手元で動かす

Python 3.10以降と FFmpeg を使います。下の例は同梱の素材で動きます。生成サービスには接続しません。

```sh
python3 -m pip install -e .
aivideo check examples/traffic-safety/project.json
aivideo captions examples/traffic-safety/dialogue.en.json \
  --duration 52.133 --translation examples/traffic-safety/subtitles.ja.json \
  --output workspaces/demo.ja.vtt
aivideo inspect assets/demo-english-preview.mp4 --fps 30 --frames --decode
python3 -m unittest discover -s tests -v
```

字幕は新しいファイルに書き出します。再実行時は別の出力名を指定してください。上の `inspect` では540p 版の全1,564フレームをデコードし、タイムスタンプを検証します。超解像の結合テストには別途モデルの重みが必要です。

[絵コンテと制作工程](PRODUCTION.md) · [英語吹き替え](docs/07-english-dub.md) · [コードのライセンス](LICENSE) · [映像と音声の利用条件](ASSETS_LICENSE.md)

## 中文简介

我个人制作的 52 秒动画短片：先完成中文版，再配上英文对白。配音时画面没有重剪，只调整台词的时间，保留了角色之间停顿和等待反应的空隙。画面和中文原声由即梦（Dreamina）生成。

仓库里是制作过程中写的 Python 工具：检查剧本和分镜是否对得上、替换指定区间的音频、导出 WebVTT 字幕，另有超分辨率处理前后的画面对比。
