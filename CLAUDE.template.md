# {{NAME}}'s AI video editor

This folder edits {{NAME}}'s raw footage into finished videos. {{NAME}} films and
gives notes; Claude cuts, designs, mixes, renders, and gets every render past an
independent reviewer before {{NAME}} sees it.

First time here, or PROFILE.md is missing? Run **/setup-video-editor**.

## About me (from PROFILE.md, {{DATE}})

- I make: {{CONTENT_TYPES}}, filmed on {{FILMED_ON}}, usually {{SPEAKERS}}.
- I post to: {{PLATFORMS}}.
- I want: {{OUTPUT_GOAL}}. Clips: {{CLIP_LENGTH}}, about {{CLIPS_PER_RECORDING}} per recording.
- Cleanup: {{CLEANUP_LEVEL}}.
- Default style: `styles/{{STYLE_SLUG}}.md` (animation: {{ANIMATION_LEVEL}}; captions: {{CAPTION_STYLE}}; zooms: {{ZOOMS}}; B-roll: {{BROLL}}).
- Sound: music {{MUSIC}} ({{MUSIC_SOURCE}}); sound effects {{SFX}}.
- Working style: {{APPROVAL}}; {{VERSIONS}} per video.
- Budget for AI services: {{BUDGET}}. Ask before anything that would go over it.
- People on camera: {{CONSENT}}
- Podcast details (if any): {{PODCAST_DETAILS}}
- Never in my videos: {{NEVER_LIST}}

## Start here

- Edit one video → **/edit-video**
- Long recording → several short clips → **/find-clips** (shortlist, I pick, then /edit-video per clip)
- Podcasts, interviews, several cameras → /edit-video and /find-clips follow `.claude/skills/edit-video/PODCAST.md`
- Learn a style from a video I like → **/learn-style**
- Index my B-roll → **/broll-index**
- Check a render → **/review-gate**
- Where my face is / where text can go → **/face-map**
- Change my answers or reconnect a service → **/setup-video-editor**

## Layout

```
videos/<job>/            raw footage for one video (never changed)
videos/<job>/edit/       everything made for that job (plan, cuts, renders, reviews, project.md)
broll/                   my B-roll + INDEX.md
styles/*.md              editing styles (defaults + mine)
scripts/                 helpers — run with $PY
tools/video-use/         video-use engine — run with $VU_PY
tools/models/            face detector model
```

## My computer

{{OS}}. {{OS_NOTE}}
In every skill, `$PY` means `{{PY_PATH}}` and `$VU_PY` means `{{VU_PY_PATH}}`
(write the real path in commands; shell variables don't carry between commands).

## Hard rules

- {{PLAN_RULE}}
- Never skip the review gate.
- Never cut inside a word; check cut edges against the audio, not just the transcript.
- Never put text over a face.
- Never re-transcribe a file that hasn't changed (transcripts are cached; transcription costs money). Log each run in TRANSCRIPTION_LOG.md.
- Fact-check claims during planning; flag them, never silently change what someone said.
- Don't reuse anyone else's footage, music, logos or exact graphics. Learn techniques from reference videos only.
- Only use music I'm licensed to post ({{MUSIC_SOURCE}}).
- Only show people who agreed to be in the video.
- Claude cannot hear audio: report loudness numbers and ask me to listen before posting.
- Never put API keys in chat or in shell commands. Never sign in, buy or upgrade anything for me.

## Rules learned

Every note I give becomes a rule here (or in my style file) with its reason, so
I never have to say it twice. Format: `- <rule> — because <what went wrong> (<date>)`
