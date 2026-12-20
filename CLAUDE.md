# Brainquake weekly content run

This repository holds the engine that makes Brainquake YouTube Shorts ("Facts that break your brain") and is the temporary public host for approved videos while they upload. Follow this runbook whenever you are asked to run the weekly Brainquake batch.

## Fixed values

- YouTube channel: BrainQuake (channel id UCOlPApFBqfPTXFt1csH_OUQ), Windsor.ai for Social Media connector `youtube`, account `236171`.
- Shorts Tracker (Claude Sheet): https://claude.ai/artifact/CXPNS3iEhzkaYtKjzmpFjX (tabs: Videos, Topic Scoreboard, Idea Backlog).
- Brand Kit: https://claude.ai/artifact/UQoyawWiq6zP7RkrXdncWa
- Daily publish slot: 1:00 PM America/Toronto, one video per day.
- Windsor's free plan allows 1 YouTube upload per day (resets at midnight Pacific).
- Hosting: branch `media` of this repo. Raw URL: `https://raw.githubusercontent.com/jacobrossdinsmore/brainquake-media/media/videos/<file>.mp4`.

## Brand rules (always)

If the `brainquake-brand` skill is listed, load it and follow it. In short: hook in the first second, Poppins captions with key words in Quake Yellow (#FFD23F), dark space backgrounds, a quake shake on the biggest reveal plus a light one at 0.35 s, last line exactly "Follow Brainquake for more facts that break your brain." over the end card, 1080x1920 at 30 fps, 20-35 s, only synthesized music and sound, every number checked against sources.

## Steps

1. **Set up.** Clone this repo, run `bash engine/setup.sh`.
2. **Read performance.** With Windsor `get_data` (call `get_fields` first) pull per-video `video`, `video_title`, `views`, `average_view_percentage`, `subscribers_gained`, `likes` for the last 28 days, account `236171`. Update the Videos tab of the Tracker through the Claude Docs connector (read the sheet first; fill Views 48h / Views 7d / Avg % viewed / Subs gained; set Status to Posted for videos that are live). Leave Revenue blank until the channel is in the YouTube Partner Program.
3. **Pick 7 videos.** Read the Topic Scoreboard and Idea Backlog. Take most ideas from the top-ranked topic and at least one from another topic. Before there is any view data, spread across topics. Vary the format (scale comparison, speed, time, what-if, quiz) so no two videos share a template. Research and verify every fact with web search; note one source per video.
4. **Make them.** Number each after the highest # in the Tracker. Write one script per video in `engine/work/` using `engine/lib.py` (see `engine/examples/` for full working scenes: `tts()` for the voice, `music()`, `brand(frame, cta_start, quakes)` for the quake shakes and end card, `rumble()`, `render()`). Draw a few stills with `stills()` and look at them before each full render. Output `BQ NNN Title.mp4`. Add each to the Videos tab with Status "Ready to post".
5. **Ask for approval.** Send the videos with SendUserFile, then a SendUserMessage listing for each: number, title, the hook line, the key fact and its source. Ask the user to reply e.g. "approve 1, 2, 4", "redo 3: punchier hook" or "skip 5". Send a push notification that the batch is ready. Do not upload anything before the user approves it in this session.
6. **Schedule approved videos.** For each approved video, in order:
   - Put the file at `videos/bqNNN.mp4` on branch `media` and push.
   - Windsor `youtube_upload_video`: account `236171`, the raw URL, privacy_status `private`, `publish_at` = the next free 1:00 PM America/Toronto slot (ISO 8601 with offset; check the Posted dates in the Tracker and existing scheduled videos), made_for_kids false, category_id `28`.
   - Title: short curiosity hook + ` #Brainquake #shorts` (max 100 characters). Description: "Brainquake: facts that break your brain." then one or two lines with the key numbers, then 3-5 topic hashtags plus #Brainquake. Tags: Brainquake plus topic tags.
   - Update the Tracker row: Status Posted, Posted date = scheduled date, File / link = the YouTube URL.
   If Windsor reports the daily upload limit, stop uploading. Tell the user which approved videos are still to post, with a suggested title, description and 1:00 PM date for each, so they can upload and schedule them in YouTube Studio themselves (they already have the files from step 5). Add those dates to the Tracker.
   After the uploads, force-push an empty `media` branch so no video files stay public.
7. **Redo** any video the user asked to change, send it again and wait for approval.
8. **Report** in two or three lines: last week's views and subscribers, the best and worst video, and what this batch focuses on.

## Never

- Never upload, schedule or make public a video the user has not approved in this session.
- Never use copyrighted music, footage, characters or real people's photos.
- Never leave video files on the `media` branch after uploading.
