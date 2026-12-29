# Two soundtracks for a 52-second animated short

[日本語](README.md) · English · [中文简介](README.md#中文简介) · [Production journal and storyboard](PRODUCTION.md)

[Watch with English subtitles](https://fengmc2001.github.io/ai-video-workflow/play.html?lang=en) · [Mandarin original](https://fengmc2001.github.io/ai-video-workflow/#film) · [Compare the same frame before and after upscaling](https://fengmc2001.github.io/ai-video-workflow/#comparison)

[![Three classmates debate the ride home](assets/showcase/film-preview.gif)](https://fengmc2001.github.io/ai-video-workflow/play.html?lang=en)

“Cycling every day is exhausting!” On the way home, one complaint gets three classmates arguing.

I made this short on my own. When I added the English dub I left the picture edit alone, so each line had a fixed window, and so did the silences where one character waits for another to react. Select a line in the transcript to hear how it fits.

## What I built

- **Script checks.** The [project validator](src/aivideo_workflow/project.py) catches missing references and lines assigned to the wrong character before I generate anything.
- **Local audio edits.** The [audio tools](src/aivideo_workflow/media.py) replace a selected interval. Sample-level tests check that the surrounding audio stays intact.
- **Timed subtitles.** I matched the [Japanese translation](examples/traffic-safety/subtitles.ja.json) to eight cue IDs in the [English script](examples/traffic-safety/dialogue.en.json). The [WebVTT exporter](src/aivideo_workflow/captions.py) rejects missing translations, overlapping cues and lines past the end of the film.

Dreamina generated the visuals and original Mandarin dialogue. The released film has 3,128 frames at 1920 × 1080 and 60 fps. The transcript page starts with the 540p preview and offers a 1080p option. Both subtitle tracks follow the English dub.

## Try it locally

Use Python 3.10+ and FFmpeg. These commands run on the included examples and never call a generation service.

```sh
python3 -m pip install -e .
aivideo check examples/traffic-safety/project.json
aivideo captions examples/traffic-safety/dialogue.en.json \
  --duration 52.133 --output workspaces/demo.en.vtt
aivideo inspect assets/demo-english-preview.mp4 --fps 30 --frames --decode
python3 -m unittest discover -s tests -v
```

Use a new filename each time you export subtitles. The `inspect` command decodes all 1,564 frames in the preview and checks their timestamps. The neural upscaling test is optional and needs the model weights.

[Production journal](PRODUCTION.md) · [Dubbing notes](docs/07-english-dub.md) · [Code license](LICENSE) · [Separate media terms](ASSETS_LICENSE.md)
