# Inspect the delivered movie locally

Start with existing evidence for this exact revision, output and stream. A current Saiakera report can answer a technical question without another render. If the user already supplied the movie, begin with that file. Identify the intended display size, language, playback speed and sidecars. Keep sensitive paths and media on the trusted host.

Use a trusted local executable only when supported and authorized. The following examples use a local MP4, a POSIX shell and installed FFmpeg tools. Set `MOVIE` to an absolute path. Use the host's deadline and output limits. No network or installation is required.

```bash
sha256sum -- "$MOVIE"
ffprobe -v error -protocol_whitelist file \
  -show_entries stream=index,codec_type,codec_name,width,height,avg_frame_rate,time_base,start_time,duration,sample_rate,channels:stream_disposition=default,attached_pic:stream_tags=language:format=duration \
  -of json "$MOVIE"
```

Record failures and the actual stream indexes. Exclude album art when choosing the picture. A listed track proves presence only. Average frame rate alone cannot locate a variable-rate event. Compare presentation timestamps in the same time base.

For a short local candidate, if full decoding is relevant and within budget, this checks the first moving-picture stream and any audio tracks. Select the intended indices explicitly for a multiversion file.

```bash
ffmpeg -nostdin -v error -xerror -protocol_whitelist file -i "$MOVIE" \
  -map 0:V:0 -map '0:a?' -f null -
```

Optional audio here permits intentionally silent work. A required missing stream still fails. For an existing Kubernetes lesson, use the installed `lesson verify BRIEF.json MOVIE.mp4` if advertised and the brief matches. Avoid redundant full decodes when its evidence already answers the question.

Inspect actual frames at the decisive event and both sides of edits. When sampling a clip, state which instants were reviewed. Record revision, file digest, track, interval, observed result and remaining gaps. Never treat a successful decode as a visual review or a human listening test.
