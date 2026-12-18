---
name: setup-video-editor
description: First-run setup for this AI video editor. Interviews the user with multiple-choice questions about what they make and how they want it to look, writes their own profile, rules and style, then walks them through every sign-up, install and connection (ElevenLabs, FFmpeg, video-use, HyperFrames) and tests it. Use when the user says "set me up", "set up the video editor", "start setup", "redo my setup", "change my style answers", or opens this folder for the first time and PROFILE.md does not exist.
---

# /setup-video-editor — interview, then connect everything

You are setting up an AI video editor for someone who may never have used a
terminal. Be warm, plain and brief. One step at a time. Never assume they know
what an API key, a terminal or a plugin is: say it in one short line when it
first comes up.

**Their taste, not anyone else's.** This kit was built by someone else for their
own videos. Never suggest, describe or default to that person's look. Every
creative default comes from this user's answers, a reference video they pick,
or the neutral defaults in `styles/*-default.md`.

Files you write in their workspace:

| File | What |
|---|---|
| `PROFILE.md` | Their answers, verbatim choices, dated. Source of truth for the rest. |
| `CLAUDE.md` | Made from `CLAUDE.template.md` + their answers. Loads every session. |
| `styles/<their-style>.md` | Their editing style, built from answers (or from /learn-style). |
| `SETUP_STATUS.md` | Checklist of every service: done / skipped / failed, with the date. |

If `PROFILE.md` already exists, ask: "Redo the whole interview, change a few
answers, or just finish connecting services?" and do only that part.

## Part 0 — Welcome (one message)

Say what will happen: about 20 quick multiple-choice questions in 5 rounds
(about 5 minutes), then setup of the tools (20–40 minutes, mostly waiting on
installs), then a short test on a clip of theirs.

Say what costs money, up front, in plain words:
- **Claude:** Claude Code needs a paid Claude plan. Pro works for setup and
  short clips; editing hour-long episodes every week uses a lot more, so heavy
  use may hit Pro's usage limits (work pauses until they reset, nothing is
  lost) and Max is the step up. Current plans: https://claude.com/pricing
- **ElevenLabs (transcription):** billed by hours of audio. On 2026-12-17 its
  pricing page listed about 5 hours a month on Free and 30 hours on Starter
  ($6/month); check https://elevenlabs.io/pricing/api for today's numbers. One
  60–90 minute episode a week fits Starter, not Free. Every file is transcribed
  only once.
- Everything else in this kit is free (music only costs if they choose a paid source).

Then a three-line glossary, once:
- **Terminal:** the text window where commands run. Claude types them; they
  only approve.
- **API key:** a long password that lets this editor use a service like
  ElevenLabs. It lives in a file on their computer, never in the chat.
- **Plugin:** an add-on for Claude Code (e.g. HyperFrames for animation).

Then start.

## Before the interview: which computer?

Check it yourself (`uname -s`; MINGW or MSYS means Windows Git Bash) and skip
question 19. On Windows, use the Windows lines in `SERVICES.md` throughout.
(Claude Code on Windows can't start without Git for Windows, so if you are
running, it's installed.)

## Part 1 — The interview

Use the **AskUserQuestion** tool (multiple choice, up to 4 questions per call,
"Other" is always allowed). If that tool is not available, post the questions
as a numbered list with lettered options and ask them to reply like "1b 2a 3c".
The full question bank with options is in `QUESTIONS.md` in this folder.
Ask rounds 1–5 in order; skip any question an earlier answer already settled
(e.g. no music → skip music mood; no long recordings → skip Q5 and Q7;
no short-form → skip Q6 and Q7; one speaker → skip Q21–Q22). Offer "Not sure, you pick" on every taste
question; when chosen, pick the most neutral option and say which you picked.

After round 3, ask once: "Is there a video whose editing you love? Paste a link
or a file and I'll study its style." If they give one, note it in PROFILE.md
and run **/learn-style** on it at the end of Part 4 (not now).

Then play it back: a 5–8 line plain summary ("You make a weekly 2-person
podcast, filmed on 2 cameras. You want 3–5 vertical clips per episode with bold
captions, light animation, no music…"). Ask "Anything to change?" and fix it.

## Part 2 — Write their files

1. `PROFILE.md`: date, every question and their answer, the reference video,
   and anything they typed in "Other".
2. `CLAUDE.md`: replace the starter CLAUDE.md with `CLAUDE.template.md` and fill each `{{…}}` from the
   profile. Paths: Mac `{{PY_PATH}}` = `.venv/bin/python`, `{{VU_PY_PATH}}` =
   `tools/video-use/.venv/bin/python`; Windows `.venv/Scripts/python.exe` and
   `tools/video-use/.venv/Scripts/python.exe`. `{{OS_NOTE}}` on Windows:
   "Commands run in Git Bash. Never use `ln -s`. Open files with notepad. Run
   renders from inside the job folder with relative paths (ffmpeg's subtitle
   filter breaks on `C:\` paths). Name the caption font (Segoe UI or Arial) in
   every build." On Mac: "Open files with `open -e`." Delete template lines that don't apply (e.g. the music rule when
   they chose no music). Keep the **Hard rules** section unchanged.
3. `styles/<slug>.md`: start from the matching default
   (`reel-default.md`, `longform-default.md`, `vlog-default.md`,
   `podcast-default.md` for podcasts and interviews) and
   rewrite every section to match their answers: animation level, caption
   style, zooms, B-roll, music, SFX, pacing, colours, fonts. Name it after them
   or their show (e.g. `styles/my-show.md`). Point `CLAUDE.md` at it as the
   default style.
4. Show them the three file names in one line. Don't paste the files.

## Part 3 — Connect and install

Read `SERVICES.md` in this folder. It lists every service, which answers need
it, the sign-up link, and the exact install and check commands. Build the list
of what THEY need from their answers, write it to `SETUP_STATUS.md`, and show it
as a short checklist before starting.

Rules for this part:
- Check before installing: run the check command first; skip what's already there.
- Run installs yourself in the terminal when you can. Ask the user only for
  things you can't do: creating accounts, signing in, copying a key, approving
  a password prompt, clicking "Allow".
- For every sign-up, give the direct link, say exactly what to click, and wait
  for "done". Never create accounts, sign in or buy anything for them.
- **API keys never go in chat or in a shell command.** Open the `.env` file in
  their text editor (`open -e <file>` on Mac, `notepad <file>` on Windows), tell
  them where to paste, and ask them to save and say "done". Then check the key
  works with the check command, which reads it from the file.
- Mac: the first Homebrew install also installs Apple's Command Line Tools.
  Warn them a pop-up may appear and it can take 5–15 minutes; it hasn't frozen.
- If a step fails twice, mark it failed in `SETUP_STATUS.md` with the error,
  tell them in one line, and move on to what doesn't depend on it.
- Update `SETUP_STATUS.md` after each step.

## Part 4 — Test drive

1. Ask them to drop one short clip (30 s – 3 min, any talking video of theirs;
   for a podcast, a 2–3 minute stretch with both people talking) into
   `videos/test/`, or give a path. Copy it there.
2. Transcribe it once (video-use `transcribe.py`, with `--num-speakers N` for
   podcasts), make a contact sheet (`scripts/contact_sheet.py`) and a face map
   (`scripts/face_map.py`, `--all-faces` for podcasts). Check the face model
   file is about 230 KB first; a tiny file means the download failed.
3. Render one short captioned piece (10 s, their caption style) and, if they
   chose animation, one HyperFrames element. Look at a still from each: the
   caption font must be the one in their style file, not a fallback. This is
   the step most likely to break on Windows; fix it here, not on episode one.
4. Show: the first 3 transcript lines (with speaker names for podcasts), the contact sheet image, and how much
   ElevenLabs it used. This proves transcription, FFmpeg, Python and the face
   detector all work.
5. If they gave a reference video in Part 1, run **/learn-style** on it now and
   merge what it finds into their style file, keeping their explicit answers
   where the two disagree (tell them where they differ).
6. Offer: "Want me to edit this test clip now?" If yes, run **/edit-video**
   (or **/find-clips** for a long episode).

## Part 5 — Hand-off

Finish with a short "how to use it" card in their words, based on their goal:
- where to drop footage (`videos/<name>/`),
- the 2–3 sentences they'll type most (e.g. "Find the best clips in
  videos/ep12", "Edit videos/ep12 into a full YouTube episode"),
- that every note they give becomes a rule in `CLAUDE.md`,
- that Claude can't hear audio, so they should always listen before posting,
- for long recordings: a rough time for their first episode (see
  `.claude/skills/edit-video/PODCAST.md` §6),
- "Say 'redo my setup' any time to change your answers."
