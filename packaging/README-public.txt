TeamCamel {version}

TeamCamel is one web page that shows which of your Claude Code sessions need
you: awaiting your input, interrupted, still working, or completed. If you
also use Codex, its sessions are on the same page. It reads Claude's and
Codex's files on your own computer only. It uses no tokens and sends nothing
anywhere.


YOU NEED

- macOS, Windows or Linux
- Claude Code, used at least once: the Code tab of the Claude desktop app, or
  the "claude" command in a terminal
- Python 3.9 or newer (the precheck tells you if it is missing)


SET UP

The easy way: double-click web/index.html inside the TeamCamel folder. It
shows these steps in your browser, with the commands for your folder ready to
copy, and tells you when TeamCamel is running.

1. Unzip, and put the TeamCamel folder where it can stay, for example in your
   home folder. Keep its files together.
   To see several computers on one page, put it instead inside a folder that
   syncs between them (Dropbox, iCloud Drive, OneDrive, Google Drive), use
   that same folder on every computer, and do steps 2 and 3 on each. Each
   computer then shows all of them.

2. Precheck. It changes nothing and tells you if anything is missing.

   macOS / Linux   Open Terminal, type "cd " (with the space), drag the
                   TeamCamel folder onto the Terminal window, press Return.
                   Then type:

                       sh precheck.sh

   Windows         Double-click precheck.bat

3. Install and start. This is done once.

   macOS / Linux   In the same Terminal window:

                       python3 teamcamel.py --install-hook

   Windows         Open the TeamCamel folder in File Explorer, click the
                   address bar, type cmd and press Enter. Then type:

                       python teamcamel.py --install-hook

                   (if "python" is not found, type "py" in its place)

   This adds one start-up line to Claude's settings file, after saving a
   backup of that file, so that TeamCamel starts by itself with every Claude
   session. It also starts TeamCamel right away.

4. Open the page in your browser and bookmark it:

       http://127.0.0.1:2263/

5. Optional, only if you want it: to have TeamCamel also start by itself
   when you log in (so its page is up after a restart, before any Claude
   session), and start again if it ever stops, type:

       python3 teamcamel.py --start-at-login

   This adds a login item: on macOS a LaunchAgent in ~/Library/LaunchAgents,
   on Linux a systemd user service, on Windows a file in the Startup folder.
   On a Mac the LaunchAgent starts a small helper app that TeamCamel builds
   there, in ~/Library/Application Support/TeamCamel, from the C source it
   carries: macOS lets an app, but not a bare script started at login, into
   a cloud-storage folder such as Dropbox, once you allow it. When the folder
   is in such a place, macOS asks once whether "TeamCamel" may access it:
   click Allow. "--no-start-at-login" takes it all away. Nothing starts by
   itself after a restart unless you ask for this.


READING THE PAGE

- Red: the session awaits your input, or was interrupted. Blue: working.
  Gray: completed.
- "Awaits input" also covers a turn that ended with a question to you in
  plain words, as the Claude desktop app marks it, and a turn whose closing
  card in the app asks you a question with answer buttons, until you answer
  it. The question is shown.
- "Working in background" means Claude's turn is over but work it started
  still runs: a command or a helper agent sent to the background, or a
  program the session started that is still busy, such as a render, a copy
  or an upload. A program started again later, by you or by a script,
  still counts: it belongs to the session whose commands named its script
  in the last 14 days. It turns to completed when that work ends. Point at
  it to see which program, since when, and its command.
- "May be stuck" (red) means such a program has used the processor nonstop
  for an hour while reading, writing and sending nothing. "stop..." next to
  it stops that program after asking you; only programs TeamCamel shows as
  a session's work, never anything else. Stopping a program on another of
  your computers is a setting, off until you turn it on.
- The number after your computer's name counts the sessions that need you. It
  also shows at the front of the browser tab's title.
- ". . ." unfolds the older sessions of a workspace. A workspace ("ws") is
  the folder a session works in. Two folders with the same name stay apart:
  each label then also names the folder it sits in.
- When you have both Claude and Codex sessions, each one carries a small
  "Claude" or "Codex" label.
- Click a session's name to open that session in its app. This works for
  sessions on the computer you are at.
- The search box at the top (Ctrl+F or Cmd+F, or /) finds any session on
  any computer, of any age, by words or parts of words of its name, its
  workspace's, or its chat: what you wrote and what Claude answered.
  Capitals do not matter; words in quotes are one phrase. Close spellings
  are found too ("Kathrine" finds "Katherine"). Names on this computer come first,
  then names on the other computers, then the chats; the closest first.
  Pick one and the page shows it and scrolls to it. Each computer searches
  its own chats; another computer's answer comes through the shared folder,
  often within a minute, and is removed after five minutes.
- The page refreshes itself every 15 seconds; the settings can change that.
- Grey sessions never count as needing you: sessions archived in Claude or
  Codex, sessions whose folder was deleted, and sessions you marked
  handled. A session needing you has a small empty square: tick it when you
  have dealt with it, and the session turns grey until it does something
  new (the arrow next to a handled one undoes it).
- A session whose folder was renamed or moved simply carries on, under the
  folder's new name; TeamCamel follows the folder (on a Mac).
- Each computer has its own column. When more sessions or computers are on
  the page than fit the window, small blinking arrows point to those out of
  view: up and down just left of each computer's column, for that column's
  sessions; left and right at the top, for columns out of view. Blue:
  working sessions that way; red: sessions needing you. Click one to go
  there.
- Under each computer's name: the Claude Code and Codex versions it runs.
  Green: the latest. Grey: not the latest. Red: may be outdated, that is
  behind a big version (for Claude Code the first two numbers, such as 2.1;
  for Codex, which is still at 0.x, four releases or more, about a month).
  Hover over a version to see the latest one.


SETTINGS

The gear at the top left opens the settings. They apply either to all your
computers or only to the computer you are at, in every browser on it; you
choose at the top of the panel. Both are kept in the shared TeamCamel folder.

- Computers: show or hide each one, and choose their order, left to right.
- Show: sessions of Claude, Codex or both, archived ones in grey or not at
  all, and their versions; computers by operating system (macOS, Windows,
  Linux).
- Look up the latest versions online, once a day: off until you turn it on.
  The page then asks the public npm registry, where Claude Code and Codex are
  published, for their latest version numbers; nothing about you or your
  sessions is sent. While it is off, the latest version seen on your
  computers counts as latest.
- Refresh: how often TeamCamel reads the sessions and the page updates,
  from every 5 seconds to every 5 minutes (15 seconds unless changed).
  Other computers' statuses come through the shared folder, at most every
  30 seconds.
- Help: short messages when pointing at things (the gear, a session's name,
  the square, the legend at the top right). Turn them off once you know
  the page.
- Colors: background, awaits input, working, completed. "Reset colors"
  brings back the usual ones.
- When a session starts needing you: a pop-up notice, a sound, a blinking
  tab title, in any combination ("Try it" shows what you chose). They work
  while the page is open in a browser tab, also when the tab is in the
  background.


OTHER COMMANDS

Type them the same way as in step 3 (python3 on macOS and Linux, python on
Windows).

    python3 teamcamel.py --check       what TeamCamel finds on this computer
    python3 teamcamel.py --stop        stop it until the next Claude session
                                       (or the next login, with the login item)
    python3 teamcamel.py --no-start-at-login
                                       take the login item of step 5 (and the
                                       Mac helper app) away
    python3 teamcamel.py --uninstall   take it out of Claude's start-up (and
                                       the login item) and stop it; then
                                       delete the TeamCamel folder



GOOD TO KNOW

- TeamCamel reads files that Claude Code keeps on your computer and serves
  its page to this computer only. It uses no tokens and contacts no online
  service, unless you turn on the daily look-up of the latest versions in
  the settings. The one thing it changes is the start-up line added in step
  3 (and the login item of step 5, if you chose it), which "--uninstall"
  takes out again.
- It shows Claude Code sessions that run on your computers, started from the
  Claude desktop app's Code tab or from a terminal. It does not show cloud
  sessions, ordinary claude.ai chats or Cowork sessions.
- Codex needs no setup: if it is installed, its sessions show. Codex
  publishes no live status, so TeamCamel works it out from the session's
  transcript. "Awaits input" is recognized when a command asks for wider
  permissions or Codex asks a question; another kind of prompt may show as
  "working". TeamCamel starts with Claude Code, so on a computer that has
  only Codex you start it yourself:  python3 teamcamel.py
- It relies on files whose form Anthropic and OpenAI may change with any
  update. If an update breaks it, look for a newer TeamCamel.
- Tested on macOS and Linux. Windows support is new and has not yet been
  confirmed on a real Windows computer.
- To show a name other than the computer's own, put that name in a one-line
  text file called "nodename" inside your .claude folder.
- TeamCamel is an independent project. It is not made or endorsed by
  Anthropic or OpenAI. Claude is a trademark of Anthropic; Codex is a
  product of OpenAI.
{home}

LICENSE

Free to use, copy, change and share. It may not be sold, nor may a product
or service whose value comes mainly from it. The terms are the MIT License
with the Commons Clause: see LICENSE.txt.
Copyright (c) 2026 Aleksandr A. Volkov. Version history: CHANGELOG.txt.
