# Video generation

## When to use this skill

- Use this skill when the user asks for a video, a video clip, or a moving version of an image or keyframe.

- Pick a route from the priority order below and follow its steps. Never promise a video before checking the route quota and status first.

- Image generation still works for this account. Make keyframes and stills with the image tool first, then animate them through one of the routes below.

## The region block (read first)

- The built-in video tool `media.generate_video` (Muse Video) is blocked for this account with error 403 "video generation is not available for this account in its country or region".

- The block follows the account region, not the location or IP. Requests already leave the VM from a United States IP and still get 403. The error never names a country.

- Evidence is 4 rejections on 5 Dec 2026 in Ghost Labs and 6 rejected shots on 6 Dec 2026 in Jajal Buat Video. Treat the block as a lasting account fact, not an outage.

- Never retry `media.generate_video`, never schedule a retry, never try it with changed arguments or through another tool or endpoint, and never use a proxy or VPN to bypass it.

- Never claim to the user that the block can be lifted by any trick. The only honest paths are the external generators below.

## Pick a route (priority order)

- Work the list top to bottom. Start with the first route that is free and running, and stop at the first route that produces a verified clip.

- Route 1 is Dreamina and Seedance through the browser. It is free, live in Indonesia, and closest to working.

- Route 2 is Google Flow through the browser. It already produced 4 verified segments, but its free credits are thin.

- Route 3 is Wan2GP on free Kaggle GPU. It has no watermark and no region block, but it is slow and still has no finished clip.

- Route 4 is HeyGen. Its quota is empty, so it is dead until a free top-up arrives.

- Route 5 is assembling from stills and voice with ffmpeg. It always works, but the result is moving stills plus voice, not AI motion.

- Route 6 is v2 versioning for assembled projects. It is not a generator. Use it to keep versions of a project built by route 5.

## Route 1: Dreamina and Seedance (browser)

- Open https://dreamina.capcut.com in a browser task. Seedance 2.0 is live in Indonesia, the Philippines, Thailand, Vietnam, Malaysia, Brazil, and Mexico, while the United States, the United Kingdom, and the European Union do not have it yet.

- Free allowance is 225 tokens per day, about 1 to 2 clips per day, clips up to 15 seconds, 9:16 vertical, 720p free, with a watermark.

- Sign in with Continue with Google using backburner036@gmail.com through the Vault Google login. The login agent did not pick the Vault login up on its own at first, so the user may need to fill the Vault form once.

- Dreamina asks for a date of birth (year, month, day) to finish creating the account. Never invent one. Ask the user and pass exactly what the user gives.

- No Dreamina or CapCut email exists in the Gmail mailbox, so the account created on 6 Dec 2026 was new. The user approved creating this one Dreamina account with this one email. That approval does not cover any other platform.

- Upload a keyframe made with the image tool as the first frame, write the shot prompt, and generate one test shot first (5 seconds, 9:16). The test shot in progress is POSE with keyframe depan pink v12.

- If Dreamina rejects a face reference or asks for payment, stop and report. Never force it and never pay without the user approving.

- Status on 6 Dec 2026 at 18:06 WIB is registration waiting on the date of birth question, with the browser task still waiting. The account name shown is AKSARA YAYA.

## Route 2: Google Flow (browser)

- Open https://flow.google.com in a browser task. The working model is Gemini Omni Flash 1.2, image to video, first frame from a reference photo, 10 seconds, 720p.

- Cost is 30 credits per 10 second clip from a daily allowance of 50 credits, refreshing at 09:50 WIB. One clip per day is realistic, plus 20 credits left over.

- The date vlog project at flow.google.com/project/be5d7768-f999-4323-ab6c-88e5591b9d2c produced 4 segments on 3 to 6 Dec 2026, each 1280x720, h264 plus AAC, 10 seconds, and each passed QC. The assembled final is 1920x1080, 24 fps, 39.51 seconds.

- Never use Flow Lite with a photo of a real face. It rejected the same face-locked prompt 3 times with "might violate our policies about generating prominent people". The block comes from the face reference, not the wording.

- Free access is not guaranteed. Google help now mentions AI Plus, Pro, or Ultra plans, so check the credit balance on screen before promising a clip.

- Keep the exact segment prompts in the project folder, one file per segment, and generate each segment once without cutting it.

## Route 3: Wan2GP on free Kaggle GPU

- Use Wan 2.2 TI2V-5B, the only freely downloadable Wan model. Wan 2.7 is not open source, so never plan around it.

- Run it through the Kaggle kernel `aksarayaya/wan2gp-ti2v-test`, using Wan2GP directly with model and cache in /tmp, T4 profile, and Lightning LoRA. Target 832x480 and about 5 seconds, because a T4 has 15 GB VRAM and the 5B model needs 24 GB for 720p.

- Reference photos live in the private Kaggle dataset `aksarayaya/date-vlog-ref`.

- Never use the old ComfyUI route. Kernel `aksarayaya/wan22-ti2v-test` sat in the queue for 3.5 hours without ever starting, while GPU quota use stayed at 152 seconds of 30 hours.

- Free GPU queues are slow. An hourly monitor was set on 6 Dec 2026 at 17:41 WIB to watch the output folder, GPU quota, and agent status, reporting only on real change.

- Status on 6 Dec 2026 at 17:41 WIB is agent active, kernel running, and no finished clip yet. Verify a clip exists before claiming progress.

## Route 4: HeyGen (quota empty)

- Read the [heygen skill](~/workspace/custom-skills/heygen/SKILL.md) and the [HeyGen connector](~/workspace/custom-connectors/custom.heygen/CONNECTOR.md) before touching HeyGen. This skill only summarizes its status.

- Account is AKSARA YAYA, backburner036@gmail.com, wallet 0.0, remaining quota 0. Every video endpoint returns 402 insufficient credit.

- Five shots were made on 24 Nov 2026 through a contest code redeemed at heygenvideo.com, using Video 1.0. Each is 5.26 seconds, 1344x768, 24 fps, h264 plus AAC, and lives in `~/workspace/cari-cuan/heygen/output/clips/shot01-05.mp4`.

- The free TTS model `heygen-voice-1-turbo-free` worked until 30 Nov 2026 and is now expired. There is no public Indonesian voice, since a language id query returns zero results.

- The only remedy is a free top-up from support@heygen.com under contest rules section 4.1. That is an external email, so it needs the user approving first under the approval gate.

- Check quota first with the helper, and never promise a HeyGen video while the wallet is 0.

```bash
python3 ~/workspace/custom-connectors/custom.heygen/bin/heygen.py me
python3 ~/workspace/custom-connectors/custom.heygen/bin/heygen.py quota
```

## Route 5: Assemble from stills and voice (always works)

- Use this route when AI motion is blocked everywhere else. It always works, and the honest label for it is moving stills plus voice, not AI motion.

- Build keyframes with the image tool first. The Shibuya keyframes live in `~/workspace/video-shibuya/`, for example `keyframe-depan-pink-v12-916.jpg`, `keyframe-jauh-pink-v12-916.jpg`, and `keyframe-detail-dada-pink-v12-916.jpg`.

- Assemble with ffmpeg 8.1.2 and the project script. The date vlog used `~/workspace/belajar-video/date-vlog/assemble_date_vlog.py` with `make_whoosh.py` for a synthesized whoosh and `music-sunny-steps.mp3` from SheetSound, free with no attribution.

- Match the output frame rate to the source clips. Forcing 30 fps on 24 fps sources duplicates frames and makes motion judder. The date vlog output is 24 fps for that reason.

- Use 0.9 second slide transitions. A 0.45 second slide reads as a harsh wipe.

- For narration, use the agent own voice or TTS. Never use the user voice without an explicit order from the user. The Ghost Labs video on 6 Dec 2026 used frames plus agent voice narration.

- Keep the prompt pack, the reference photo, one prompt file per segment, and the assembled output in the project folder, and record the QC result next to them.

## Route 6: Version assembled projects with v2

- v2 is version control for code-edited video projects, not an editor and not a generator. The binary is `~/workspace/v2-video/v2`, from repo agentnativeinc/v2, MIT license.

- Local commands init, save, diff, log, and restore are verified working and cost 0. They fit projects assembled by route 5.

- Never push a project to v2.video without an explicit order from the user for that one project. A push sends the prompts, every text file, the full git bundle, and every media file to their server.

- Never init a project in the home folder, Desktop, Documents, Downloads, or /tmp. The tool itself refuses those places.

## Verify the result

- Check every finished clip with ffprobe before reporting it done. A file that exists is not proof that it plays.

```bash
ffprobe -v error -show_entries format=duration,size -show_entries stream=width,height,r_frame_rate,codec_name -of default=noprint_wrappers=1 <file>.mp4
```

- Confirm the duration matches the plan, the codec is h264 with AAC audio, and the resolution matches the route promise, for example 1280x720 for Flow or 1344x768 for HeyGen.

- Extract frames at the start, middle, and end and look at them. Check that the face matches the reference, that no text or watermark appears unless the route is known to add one, and that no limb is cut off by the crop.

- For a multi-shot video, check the cut points and the frame rate first. Judder at a cut usually means a frame rate mismatch, not a bad clip.

- Report the verified numbers (duration, resolution, fps, size) and the file path. Never report a clip as done from a log line alone.

## Do not do this

- Never retry `media.generate_video` in any form, and never schedule a retry. The 403 is a lasting account restriction.

- Never use a proxy or VPN to bypass the block. The block follows the account, so it would not work, and working around an access denial is forbidden.

- Never tell the user the block can be lifted. The honest answer is that external generators are the only path.

- Never invent a date of birth, a password, or any credential for any generator. Ask the user when a form needs a value only the user knows.

- Never pay, submit anything paid, create a new account, or send an external email without the user approving that exact action first. One approval covers one platform, one agent, and one named email.

- Never use the user voice for narration without an explicit order. Never push a v2 project without an explicit order for that project.

- Never log in to X from the VM browser to post a video. Post through the path that already works, such as tweetkit or Buffer.

## Available connectors

- [HeyGen](~/workspace/custom-connectors/custom.heygen/CONNECTOR.md) for quota checks, TTS, and video generation through the local helper, with keys through the Secure Vault.

- [Kaggle](~/workspace/custom-connectors/custom.kaggle/CONNECTOR.md) for listing kernels and GPU quota on the Wan2GP route.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [Dreamina](https://dreamina.capcut.com/) for Seedance image to video generation. Carry the keyframe file, the shot prompt, and the Vault Google login for backburner036@gmail.com into the browser task, and verify the generated clip downloads as a valid MP4.

- [Google Flow](https://flow.google.com/) for Veo image to video clips from a reference photo. Carry the reference photo and the exact segment prompt into the browser task, and verify the credit balance on screen plus the downloaded clip.

- [Wan2.2 on GitHub](https://github.com/Wan-Video/Wan2.2) for the open source model and docs behind route 3. Use it to check model sizes and VRAM needs before choosing a Kaggle profile.

## Alternatives for better results

- Make keyframes with the image tool before any video step. A strong first frame fixes the face, the outfit, and the framing for every generator downstream.

- Split a long video into 5 to 10 second shots with one prompt each, generate each shot once, then assemble. Long single generations fail more often and waste the daily quota.

- When every AI motion route is blocked or out of quota, fall back to route 5 and say so plainly. A finished assembled video beats a promised AI clip that never arrives.

- Check the [heygen skill](~/workspace/custom-skills/heygen/SKILL.md) for HeyGen detail, the [video-qc skill](~/workspace/custom-skills/video-qc/SKILL.md) for clip checks, and the [video-editing skill](~/workspace/custom-skills/video-editing/SKILL.md) for assembly technique.
