"use strict";
const byId = id => document.getElementById(id);
const film = byId("film");
const tracks = [...film.querySelectorAll("track")];
const switches = document.querySelectorAll("[data-lang]");
const query = new URLSearchParams(location.search);
const full = query.get("quality") === "full";
let lang = query.get("lang") === "en" ? "en" : "ja";
const currentTrack = () => tracks.find(t => t.srclang === lang);
const say = (id, ja, en) => { byId(id).textContent = lang === "ja" ? ja : en; };

function markCue() {
  const cue = currentTrack().track.activeCues?.[0];
  byId("lines").querySelectorAll("button").forEach(button => {
    if (cue?.id === button.dataset.cue) button.setAttribute("aria-current", "true");
    else button.removeAttribute("aria-current");
  });
}

function transcript() {
  const active = currentTrack();
  byId("lines").replaceChildren();
  const notice = byId("status");
  notice.hidden = false;
  if (active.readyState === 3) {
    say("status","字幕を読み込めませんでした。動画はそのまま再生できます。","The subtitles could not load. You can still play the film.");
    return;
  }
  if (active.readyState !== 2) {
    say("status","字幕を読み込んでいます。","Loading subtitles…");
    return;
  }
  notice.hidden = true;
  for (const cue of active.track.cues) {
    const row = document.createElement("li");
    const jump = document.createElement("button");
    jump.type = "button";
    jump.dataset.cue = cue.id;
    const time = document.createElement("time");
    time.textContent = "0:" + String(Math.floor(cue.startTime)).padStart(2, "0");
    const line = document.createElement("span");
    line.textContent = cue.getCueAsHTML().textContent.replaceAll("\n", lang === "ja" ? "" : " ");
    jump.append(time, line);
    jump.onclick = () => {
      film.currentTime = cue.startTime + 0.01;
      if (film.getBoundingClientRect().top < 0) film.scrollIntoView({ block: "start" });
      film.play().catch(() => film.focus());
    };
    row.append(jump);
    byId("lines").append(row);
  }
  markCue();
}

function useLanguage(next) {
  lang = next;
  document.documentElement.lang = lang;
  say("meta","英語吹き替え・日本語字幕　/　52秒","English dub and subtitles　/　52 seconds");
  say("title","電動自転車、もう乗っていい？","The e-bike debate");
  document.title = byId("title").textContent + " · Fengmc";
  say("description","自転車で毎日通うのはもう疲れた。放課後の帰り道、リン・ハオのひと言から、友だち3人の議論が始まります。","Lin Hao is tired of cycling to school. On the walk home, a casual remark sparks a debate between three friends.");
  say("original","中国語のオリジナル版 ↗","Mandarin original ↗");
  say("quality",full ? "540p に切り替える" : "1080p で見る",full ? "Switch to 540p" : "Watch in 1080p");
  say("note","字幕は作中の会話を訳したものです。日本の交通ルールを説明する動画ではありません。","The dialogue reflects the setting of this story. Local rules vary.");
  say("toc","台詞から再生","Play from a line");
  say("making","映像をそのままに、声と字幕を替える","Two soundtracks, one cut");
  say("process","中国語版と英語版で同じ映像を使い、英語の台詞8本に開始・終了時刻を付けました。日英の字幕は共通の台詞 ID で対応付けています。右上で言語を切り替えても、再生位置は変わりません。","I kept the same picture for both soundtracks and timed eight lines of English dialogue. The Japanese and English subtitles share the same cue IDs, so you can change languages without losing your place.");
  say("source","制作手順と Python コード ↗","Production notes and Python code ↗");
  say("compare","超解像の前後を見比べる ↗","Compare frames before and after upscaling ↗");
  byId("source").href = "https://github.com/Fengmc2001/ai-video-workflow" + (lang === "en" ? "/blob/main/README.en.md" : "");
  byId("quality").href = "play.html?lang=" + lang + "&quality=" + (full ? "preview" : "full");
  switches.forEach(btn => btn.setAttribute("aria-pressed",String(btn.dataset.lang === lang)));
  tracks.forEach(item => { item.track.mode = item.srclang === lang ? "showing" : "disabled"; });
  transcript();
}
if (full) film.src = "media/traffic-safety-english-fengmc-1080p60.mp4";
tracks.forEach(item => {
  item.addEventListener("load", transcript);
  item.addEventListener("error", transcript);
  item.track.addEventListener("cuechange", markCue);
});
switches.forEach(btn => btn.onclick = () => {
  const url = new URL(location.href);
  url.searchParams.set("lang", btn.dataset.lang);
  history.replaceState(null, "", url);
  useLanguage(btn.dataset.lang);
});
film.addEventListener("timeupdate", markCue);
useLanguage(lang);
