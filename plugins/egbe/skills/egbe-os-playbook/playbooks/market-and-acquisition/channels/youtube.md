# YouTube

Use this for an organic YouTube channel the founder controls: Shorts, long
videos and the path from them to the product. A request for one script or one
video can start here without a channel plan; the caps, cadence and decision
points below apply when the channel will publish repeatedly. YouTube's features
and policies change often: check the current YouTube Help pages before relying
on a link feature, a metric definition or a policy rule. No Egbe skill uploads
to or operates a YouTube channel: the founder, or a tool the founder controls,
does that. Egbe has no YouTube read that returns view counts or a channel's
recent videos: for research, read the public video and channel pages (with
`egbe-os-search` or `egbe-os-scrape` where their contracts fit), or use a tool
the founder controls.

## Decide whether YouTube fits

YouTube is a slow, compounding channel. Agree what it is for before producing
anything: reach for the brand, or people who reach the product and take the
action the business is judged on. Views and subscribers are early signals, not
the outcome.

Set expectations from comparable channels, not from viral examples. In vidIQ's
2026 study of new channels that posted at least ten Shorts in their first 90
days, the median Short had about 1,300 views after 30 days, and the median did
not rise from the first to the tenth upload
([source](https://vidiq.com/research/youtube-first-10-videos-study/)): growth
comes from single outliers, not from accumulation. Check the founder's space
with the outlier method below before promising more. A brand channel that posts
product demos, or a channel with nobody on camera, may start lower than
person-led channels in the same space; treat this as a risk to check against
comparable channels, and say what will stand in for a person (one consistent
narrator voice and one recognisable visual style, for example).

## Plan the path to the product

Organic Shorts cannot carry a clickable link in the description or comments.
Before the first Short, decide where viewers can click:

- a long video (or another video) set as each Short's **Related video**, with
  the tagged link (UTM) in its description and pinned comment;
- the channel header links;
- the descriptions of long videos.

Clickable links in descriptions and channel details, pinned comments and
chapters need YouTube's advanced features: phone verification plus enough
channel history, or ID or video verification, which not every creator can use
([eligibility](https://support.google.com/youtube/answer/9891124)). Check the
channel's access first. Until it has them, the long video and the Short cannot
carry a clickable path to the product: plan the first videos for reach and say
the product's name or address plainly where it answers the viewer.

Publish the long video first, so every Short can point to it from day one. Each
long video should pay off the Short's promise in its first seconds and mostly be
useful content, with the product named plainly where it answers the viewer's
question. Expect only a small share of Short viewers to open the Related video;
plan the funnel with that drop in mind.

## Find topics that can break out

Look for what is breaking out now, on small channels, in the chosen format:

- Compare a video's views with the **median** of the same channel's recent
  videos of the same format (Shorts with Shorts), not with its subscriber count.
  Around 3× is a breakout, 10× strong. Ignore videos younger than about two
  days.
- Treat a topic as open when two or three independent small or young channels
  had outliers on it in the last few months, and a larger channel shows demand.
- Check saturation right before scripting: many near-identical recent uploads of
  the same angle and title template mean a new angle, not new wording.
- Search in the viewer's words ("how to get first customers"), not category
  labels, with two or three phrasings per topic.
- In the founder's space, prefer famous, nameable stories and honest real
  numbers; avoid tool lists, "X just killed Y" and hype formats that bring
  viewers who will never use the product.

Copy a reference's format and mechanics, never its scenes, wording or footage.

## Make the video

The topic, title and first frame decide most of the result before a word is
written. Build the package first: a one-sentence angle with a tension in it,
a title of about 50 characters that does not spoil the payoff, the image and
question visible at the first frame, and where the answer lands. Packaging is
never stronger than the facts.

For a Short:

- Something moves and a voice or sound starts at the first frame; no logo,
  greeting or intro. The setup is clear within about two seconds.
- Something changes at least every two seconds; the payoff lands in the last
  third, then the video ends. No recap, subscribe request or "follow for part 2".
- One idea, one or two numbers, each translated into an everyday comparison.
  Every number comes from a source file with a quote and a link, never from
  another video.
- A Short that loops (the last line runs into the first) earns rewatches.
- On a business channel, make each video useful to a broad viewer on its own:
  a video that retells the product's positioning or ends on a slogan reads as an
  ad and is swiped. Keep the brand small and leave the ask to the long video.

Rotate the hook type and structure so consecutive videos do not share one
skeleton. Version every render and keep it; never overwrite a published file.

## Follow YouTube's policy

AI use is allowed; the label does not reduce reach. YouTube acts against the
result, at channel level: templated, repetitive, mass-produced or deceptive
uploads. Give each video its own concept and story arc, source the facts, and
keep human approval of the topic, script and final cut. Disclose AI use
when content seems realistic: a real person made to say or do something, an
altered real event or place, a realistic scene that did not happen, or AI music
that is the main focus; animation and a synthetic narrator in a storyteller
role do not need it
([disclosure](https://support.google.com/youtube/answer/14328491)). Channels that
keep not disclosing can lose videos or monetization. A synthetic voice never claims personal experience as a human
founder or customer. Use only assets, music and fonts licensed for business
use; keep a record of each asset's source and licence; never evade Content ID.

## Produce in stages the founder approves

Each stage freezes its output before the next one starts, so a later fix does
not silently change an approved choice:

1. **Package**: angle, title, first-frame image and question. The founder picks
   one of two or three.
2. **Facts**: every number and named claim with its source quote and link.
3. **Script**: the voice text, checked by a reader who did not write it: does
   the first line hook, does an outsider follow, is every promise paid, does it
   read like an ad. The founder approves the text.
4. **Voice**: the founder approves the cost before any paid generation; the
   voice is generated once from the approved text.
5. **Picture and render**: for an animated video with a voice-over, follow
   `egbe-os-product-demo-video` (animated explainer); for a screen recording,
   its walkthrough steps. Check the render before the founder sees it.
6. **Upload pack**: the exact title, description, tags, captions file, Related
   video, publication time and channel settings. The founder approves these
   exact texts.

Keep every version and a one-line note of what changed and why, beside the
current task in `egbe-docs/marketing/`; an explicitly requested path takes
precedence. When the founder rejects a version, find the cause ("reads like
an ad", "the hook is weak") and fix that class of problem in the method or
script rules, not only in that video.

## Upload and schedule

Preparing scripts, videos and upload texts does not authorize uploading,
scheduling, editing the channel or answering comments. Uploading happens from
the founder's channel: by the founder in YouTube Studio, or by a tool the
founder controls (for example their own Google Cloud app with the YouTube Data
API; an app in Google's "testing" mode needs its sign-in renewed every 7 days).

Before the first upload, check in YouTube Studio which features the channel
has: phone verification unlocks custom thumbnails; clickable links, pinned
comments and chapters need advanced features (see the path to the product).
Once they are available, set the channel header links with tagged URLs.

For each video:

- Upload the approved MP4 as **private**. A vertical video up to three minutes
  becomes a Short; a long video gets the chapter lines (`0:00 Title`) in its
  description when the channel has chapters.
- Paste the approved title and description; when the channel has clickable
  links, add the tagged product link to a long video's description (and a
  pinned comment); 2-5 real topic hashtags.
- Upload captions from the script (an SRT), not automatic captions.
- Audience "not made for kids"; the matching category; "AI use" (in the
  Attributes section) set as the policy section requires.
- For a Short, set the Related video to the long video it points to.
- Wait until processing finishes, then schedule the agreed time. Spread uploads
  rather than publishing many similar videos at once.
- Never re-upload a published video to fix a detail: its views and position are
  lost. Title, description and captions can be edited later.

## Check after upload

Right after processing and again when it goes public, check the live video,
not the file:

- it plays to the end in the intended format (a Short opens in the Shorts
  player), at full resolution, with sound from the first frame;
- loudness reads near 0 dB in the player's "Stats for nerds" (content loudness);
- captions, title, description and chapters are the approved ones;
- the Related video link opens the right video, and the tagged product link
  opens the product with its tags intact;
- the publication time is the agreed one.

Record each published video in the project's results: date, link, format, first
line of the hook, link tag, then the readouts below.

## Interpret results

Read each video at 48 hours, 7 days and 28 days from YouTube Studio's analytics
(the founder, or a read-only export they share); public view counts alone show
neither retention nor clicks, so say which you had. Before publishing, write
down what you expect (how many stay past the first seconds, where viewers drop)
and compare at 7 days: it shows whether the team's judgment of hooks is right.

Since March 2025 a Shorts view counts every play or replay
([source](https://support.google.com/youtube/answer/10059070)), so compare engaged views,
"viewed vs swiped away", average percentage viewed and Related-video clicks
against the channel's own recent Shorts of similar length; YouTube publishes no
benchmarks. Do not judge a Short before 48 hours; read it at 7 days. Tag every
link (UTM) and judge the channel by visits and sign-ups attributed to YouTube
over the agreed window. With a handful of events, say it is too early to tell.

Agree a decision point before launch, for example after about 30 Shorts: keep
the formats with the best engaged views and Related-video clicks; if no Short
beat about 3× the channel median and YouTube brought no attributable sign-ups,
change the topic or format rather than posting more of the same.
