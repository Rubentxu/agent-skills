# Speech, sound and captions

First identify the intended playback. A silent loop, a rehearsal with timing marks, a narrated lesson and a multilingual master have different requirements. Check which audio and subtitle tracks the intended player actually selects, including external files.

## Listen in context

- Play the critical sentence with music, effects and images at normal speed. Record the first lost word, sudden level change, distorted consonant or competing cue. If useful, compare the voice alone at a comparable listening level. Reduce the competing effect locally before regenerating speech.
- Check visible events against sound at the beginning, around cuts and near the end. Separate constant offset from increasing drift. Use presentation timestamps and the montage clock. A pose held in world time does not pause narration.
- Distinguish an audio stream, a tone, measured clipping and intelligible speech. Check that the selected language and content are correct. A pulse test measures synchrony. If playback is unavailable, leave intelligibility NOT_RUN. If the file contains only guide tones and speech is required, the speech requirement fails.

## Read the actual player

Inspect the cue just before, during and after a cut. At delivery size check line breaks, speaker changes, signs, meaningful names and overlap with faces, diagrams and player controls. Read the text at normal speed. Flag the first unreadable phrase and the interval involved. Timing validation cannot establish readable contrast.

## Reuse the master

Discover the installed operations before relying on them. A guide WAV can be separate from the MP4. A mix in guide-only mode contains no voice. For an external WebVTT text correction use the supported `narration correct` route by cue ID with a fresh destination. Compare movie digests, cue IDs, timings and untouched text. Replay the revised cue with the intended file. If captions are burned in, changing a sidecar cannot repair those pixels.

For the v1 correction contract, read the cue identifier in the original WebVTT. Save this example as a fresh `fix.json` only after adapting its ID and text.

```json
{"schema":"saiakera.narration-corrections.v1","corrections":[{"id":"cue-003","text":"Sigue la acción."}]}
```

```bash
saiakera narration correct marks.mp4 marks.vtt fix.json es.vtt
```

Check `corrected_ids`, `timings_preserved` and `muxed_mp4.unchanged`. A flat ID-to-text object is invalid. The original sidecar still exists. Explicitly select the new file in the player and verify the actual delivery picks it up.
