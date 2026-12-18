# Your AI video editor

1. **Get this folder:** on the GitHub page, click the green **Code** button →
   **Download ZIP**, and unzip it somewhere easy (e.g. Documents). If you copy
   the folder later, keep the hidden `.claude` folder inside it (that's where the
   editor's skills live; Mac: Cmd+Shift+. in Finder shows hidden files; Windows:
   View → Show → Hidden items).
2. **Windows only:** install Git for Windows first (https://git-scm.com/downloads/win,
   default options). Claude Code needs it.
3. Install Claude Code (https://claude.com/claude-code) and sign in (paid Claude plan).
4. Open this folder in Claude Code (desktop app: Code tab → choose this folder;
   or in a terminal: `cd` into this folder, then type `claude`).
5. Type: **set me up**

Claude will ask about 20 quick multiple-choice questions about your videos,
then walk you through each sign-up and install (about 20–40 minutes), then test
everything on a short clip of yours.

**Costs:** a paid Claude plan (Pro to start; heavy weekly editing may need Max)
and ElevenLabs for transcription (free tier for testing; about $6/month for a
weekly hour-long show). Setup explains both before anything is installed.

No kit, just a prompt? `PROMPT.md` sets up a lighter version in an empty folder.

After that, drop footage into `videos/<name>/` and say things like
"find the best clips in videos/ep12" or "edit videos/ep12 into a YouTube episode".
