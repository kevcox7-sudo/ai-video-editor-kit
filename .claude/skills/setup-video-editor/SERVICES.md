# Services, sign-ups and installs

Install only what the user's answers need. For each item: run the **Check**
first; if it passes, mark it done and move on. Links and versions were checked
on 2026-12-17; if a page has moved, search for the current one.

Commands are for the shell Claude Code runs in: Terminal on Mac, Git Bash on
Windows (Claude Code on Windows needs Git for Windows, so Git Bash is there).
Each step gives a **Mac** and a **Windows** line.

**Windows notes**
- Skip Homebrew. The installer is `winget` (built into Windows 10/11). A newly
  installed command may not be found until Claude Code restarts: if a check
  fails right after an install, ask them to close and reopen Claude Code.
- Python lives at `.venv/Scripts/python.exe`, not `.venv/bin/python`.
  Wherever this kit says `.venv/bin/python` (also `tools/video-use/.venv/bin/python`),
  use the `Scripts/python.exe` form. CLAUDE.md records this for them.
- Never use `ln -s` (Windows links need admin or Developer Mode). Step 5 uses a
  pointer file; B-roll on another drive is read from its path directly.
- Open files for them with `notepad <file>`.
- Fonts: video-use's subtitles default to Helvetica and its timeline view to
  Mac fonts. On Windows name a Windows font in the style file (Segoe UI or
  Arial for captions, Consolas for monospace) and pass it in every caption
  build; check the test render's captions on a still.
- Burned-in subtitles: ffmpeg's subtitle filter can break on `C:\...` paths.
  If a render fails there, burn the subtitles in a separate ffmpeg pass run
  from the subtitle file's folder with a relative file name.
- HyperFrames and /watch are not yet proven on Windows: the Part 4 test drive
  renders one captioned piece and one animation before she relies on them.

## Always needed

### 1. Homebrew (Mac only — skip on Windows)
- Check: `brew --version`
- Install: give them this line to paste in their own Terminal, because it asks
  for their Mac password:
  `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"`
  Then run the two "Next steps" lines it prints. Link: https://brew.sh

### 2. FFmpeg (cuts and renders video)
- Check: `ffmpeg -version && ffprobe -version`
- Mac: `brew install ffmpeg`
- Windows: `winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements`

### 3. git and uv (download tools, manage Python)
- Check: `git --version && uv --version`
- Mac: `brew install git uv`
- Windows: git is already there (Claude Code needs it); `winget install --id astral-sh.uv -e`

### 4. Python helpers for this kit
- Check: Mac `.venv/bin/python -c "import cv2, PIL, numpy"` · Windows `.venv/Scripts/python.exe -c "import cv2, PIL, numpy"`
- Install: `uv venv .venv && uv pip install --python .venv -r requirements.txt`
- Face detector model (free, Apache-2.0, from OpenCV):
  `mkdir -p tools/models && curl -L -o tools/models/face_detection_yunet_2023mar.onnx https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx`
  Check the file is about 230 KB (`wc -c`); a file under 10 KB is an error page,
  so download again.

### 5. video-use (open-source editing engine: transcribe, cut, render)
- Repo: https://github.com/browser-use/video-use (open source)
- Check: `test -f .claude/skills/video-use/SKILL.md` and
  `tools/video-use/.venv/bin/python -c "import librosa"` (Windows: `.venv/Scripts/python.exe`)
- Install (same on Mac and Windows):
  ```
  git clone https://github.com/browser-use/video-use tools/video-use
  cd tools/video-use && uv sync && cd ../..
  ```
  Then register it as a skill with a pointer file, not a link: write
  `.claude/skills/video-use/SKILL.md` with the `name` and `description`
  frontmatter lines copied from `tools/video-use/SKILL.md` and one body line:
  "The full skill is `tools/video-use/SKILL.md`. Read it now; helpers are in
  `tools/video-use/helpers/`." 
- `tools/video-use/install.md` may say to clone into `~/Developer` and register
  the skill in `~/.claude/skills`. Ignore those two steps: this kit keeps it in
  `tools/video-use` and uses the pointer file above. Follow anything else it adds.

### 6. ElevenLabs account + API key (transcription with word timings)
Needed so the editor can "read" the video and cut between words.
1. Sign up: https://elevenlabs.io/app/sign-up (Google sign-in is fine).
2. Plan: billed by hours of audio. On 2026-12-17 the pricing page listed about
   5 hours/month on Free and 30 hours on Starter ($6/month); confirm at
   https://elevenlabs.io/pricing/api. Free covers the test and a few short
   videos; a weekly hour-long podcast needs Starter. Match it to their budget
   answer and tell them which fits; they upgrade themselves, never you.
3. Create a key: https://elevenlabs.io/app/settings/api-keys → "Create API key".
   If it offers permissions, it needs **Speech to Text** (and **Music** /
   **Sound Effects** if they chose ElevenLabs music or SFX).
4. Make the file and open it for them to paste into:
   `cp tools/video-use/.env.example tools/video-use/.env 2>/dev/null || printf 'ELEVENLABS_API_KEY=\n' > tools/video-use/.env`
   then open it: Mac `open -e tools/video-use/.env` · Windows `notepad tools/video-use/.env`
   Tell them: "Paste your key right after `ELEVENLABS_API_KEY=`, no spaces,
   save, close, and say done." Never ask them to paste the key in chat.
- Check (reads the key from the file, prints only the status code):
  ```
  set -a; . tools/video-use/.env; set +a; curl -s -o /dev/null -w "%{http_code}\n" -H "xi-api-key: $ELEVENLABS_API_KEY" https://api.elevenlabs.io/v1/user
  ```
  200 = working. 401 = key wrong or not saved. A key with limited permissions
  may get 401 here but still transcribe: then confirm with the test clip instead.
- Costs: transcripts are cached per file, so each recording is transcribed once.
  Keep a running log in `TRANSCRIPTION_LOG.md` (date, file, minutes).

## Needed if animation ≥ "A little", captions ≠ "Simple/None", or behind-head captions

### 7. Node.js 22.19+ (runs HyperFrames)
- Check: `node --version` (must be v22.19 or newer)
- Mac: `brew install node` · Windows: `winget install --id OpenJS.NodeJS.LTS -e`

### 8. HyperFrames (open-source motion graphics, captions, SFX blocks, by HeyGen)
- Repo: https://github.com/heygen-com/hyperframes
- Check: `claude plugin list 2>/dev/null | grep -i hyperframes`
- Install: run these yourself in the shell:
  ```
  claude plugin marketplace add heygen-com/hyperframes
  claude plugin install hyperframes@hyperframes
  ```
  If `claude` isn't found (common in the desktop app), ask them to type
  `/plugin marketplace add heygen-com/hyperframes`, then
  `/plugin install hyperframes@hyperframes` into the Claude Code chat box.
  If that fails too, use `npx --yes hyperframes ...` on the command line
  (video-use supports it) and note it in SETUP_STATUS.md.
  Then tell them to restart Claude Code (type `/exit`, then `claude` again in this
  folder, or reopen the folder in the app) so the plugin loads.

## Optional — offer only if their answers point to it

### 9. /watch plugin (study a reference video from a link)
Offer if they gave a reference link or chose "Learn it from a video I like".
It works without any key. Its README offers an optional Gemini key "pasted in
the chat": don't. If they want it, create `~/.config/watch/.env`, open it in
their text editor and have them paste the key there themselves.
```
claude plugin marketplace add bradautomates/claude-video
claude plugin install watch@claude-video
```
(Desktop app: type the same two lines in the chat box with `/plugin` in place of `claude plugin`.)
### 10. yt-dlp (download their own videos or a reference from a link)
- Check: `yt-dlp --version` · Mac: `brew install yt-dlp` · Windows: `winget install --id yt-dlp.yt-dlp -e`
- Only for their own videos or for studying a reference; never re-post someone else's footage.

### 11. Music (if they chose music)
Tell them the licence rule plainly: anything they post needs music they're
allowed to use commercially. Options, matched to budget:
- **Add music in the app** (Instagram/TikTok library): free, licence handled
  by the app. Deliver the video without music.
- **Free library**: YouTube Audio Library (https://studio.youtube.com → Audio
  Library) for YouTube; check each track's licence for other platforms.
- **ElevenLabs Music**: generated per video; commercial use needs a paid plan
  (check https://elevenlabs.io/pricing). Uses their ElevenLabs credits.
- **Paid library** (e.g. Epidemic Sound, Artlist): they sign up themselves.
Write the chosen source into CLAUDE.md as a rule.

### 12. B-roll
- Their own clips: make `broll/`, have them drop footage in (or link a drive:
  on Mac `ln -s "/Volumes/<Drive>/<folder>" broll/<name>`; on Windows give
  /broll-index the drive path, e.g. `E:/Footage`), then run **/broll-index**.
- Stock: Pexels (https://www.pexels.com/videos/) and Pixabay are free for
  commercial use; note each clip's source in the job's `plan.md`.

### 13. A second AI reviewer (built in)
The review gate uses a different Claude model to check each render. Nothing to
set up; if their plan only offers one model, the gate uses a fresh agent.

## Never
- Never create accounts, sign in, enter payment details or upgrade a plan for them.
- Never print, echo or paste an API key; never put one in a command line.
- Never install paid software or anything from an unofficial source.
