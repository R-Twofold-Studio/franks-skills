---
name: youtube-transcript
description: Fetch a YouTube video's transcript fast in the built-in browser with one navigate and one JavaScript call. Use when the user wants a YouTube transcript, summary, notes or quotes from a video.
---

# YouTube transcript (fast path)

Goal: get the transcript in 2 tool calls. Don't take screenshots, search for buttons or click through the page.

## Steps

1. Open the video: `preview_start` with the URL, or `navigate` if a tab is already open. Load the browser tools in bulk first if they're deferred.
2. Run the script below with `javascript_tool` on that tab. It waits for the page, expands the description, clicks "Show transcript", waits for the lines and returns them.
3. If `status` is `NO_TRANSCRIPT_BUTTON`, the video has no captions. Tell the user and stop.
4. Use the lines for whatever the user asked for (summary, notes, search). Don't paste a full transcript of someone else's video into chat. Summarize it or quote short parts.

## Don't use

- The direct caption URL (`captionTracks[].baseUrl`, `timedtext`). YouTube now returns an empty body without a token, so it fails.
- Clicking by ref. The "...more" button is often off-screen and the click fails.

## Script

```js
const t0=performance.now();const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const until=async(f,ms=10000)=>{for(let i=0;i<ms/200;i++){const v=f();if(v)return v;await sleep(200)}return null};
const SEG='ytd-transcript-segment-renderer, transcript-segment-view-model';
let segs=document.querySelectorAll(SEG), status='ok';
if(!segs.length){
 await until(()=>document.querySelector('#description-inline-expander'));
 document.querySelector('#description-inline-expander #expand')?.click();
 const b=await until(()=>[...document.querySelectorAll('button')].find(x=>/show transcript/i.test(x.innerText||x.getAttribute('aria-label')||'')),5000);
 if(!b) status='NO_TRANSCRIPT_BUTTON'; else {b.click(); await until(()=>document.querySelectorAll(SEG).length)}
 segs=document.querySelectorAll(SEG);
}
// strip the screen-reader duplicate ("1:01 1 minute, 1 second ...")
const lines=[...segs].map(s=>s.innerText.replace(/\s+/g,' ').trim().replace(/^(\d+(?::\d+)+)\s+(?:\d+ (?:hours?|minutes?|seconds?),?\s*)+/,'$1 '));
({status,title:document.title,count:lines.length,ms:Math.round(performance.now()-t0),lines})
```

For a long video, if the result gets cut off, add `.slice(0,400)` or join the lines into one string and return it in parts.
