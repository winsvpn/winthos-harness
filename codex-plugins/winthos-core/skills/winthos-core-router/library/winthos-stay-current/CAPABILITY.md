---
name: stay-current
description: Find the newest stable version live and update libraries, tools, drivers, firmware and systems safely. Use when versions are chosen, checked, upgraded or pinned, for outdated or end of life software and dependencies, before a graphics driver (NVIDIA, CUDA), firmware or operating system update with a restart, or when an update seems to have no effect.
---

# Newest stable, looked up and proved

This text ends with a section named "Report". If that is missing, your app cut the text off: open this file and read the rest.

**The rule.** Use the newest stable version of libraries, tools, drivers, firmware and programs. Look it up live, because what you remember is old. Name version and date. Keep an older one only for a reason that you name.

**Looking is free. An update is a change.** Do it when the person asked for it, or when the task cannot be done without it, and then say so. When you see something old beside your task, say it in one line and leave it as it is. Do not restart a machine and do not write firmware when nobody asked for that.

## 1. What "stable" means

| You see | It means | Take it? |
|---|---|---|
| A plain number such as 3.2.1, called stable, latest or generally available | finished | yes |
| alpha, beta, rc, preview, nightly, canary, dev, snapshot, milestone | not finished | only to try it out |
| LTS, long-term support | repairs for years | yes, for things that must run for a long time |
| Current, STS, interim, new feature branch | finished, but short support | yes, if you will update again before that support ends |
| Maintenance, security only | only the worst faults are repaired | plan the move |
| End of life, archived, deprecated, yanked | nobody repairs it, or it was taken back | replace it |
| 0.x | each step may break something | yes, but read the notes first |
| "latest" as the name of a download or a container | only a name, and it can move | write down the real number |

**When the newest and the long-term version differ,** take the one that the maker recommends for your use. For a server or a product in use that is often the long-term one.

**Good reasons to keep an older version:** the maker recommends it for this use. One part does not work with the new one yet: name that part. The device or the system is too old for it. The new one has a known fault that hits this case: give the link. A package is only hours old and repairs no security hole: a harmful package is mostly found within a few days.

**No reasons:** "it works", "I remember this number", "the example used it".

## 2. Look it up live

1. **What is there now?** Ask the program, the lock file or the machine. Do not trust a README or your memory.
2. **What is the newest stable one?** Ask the maker: its registry, its release page, its documentation. The commands for each world are in `references/commands.md`. A blog, a forum or an answer of an AI is only a hint.
3. **How old is it, and how long does it get repairs?** Note the date and the end of support.
4. **What breaks?** Read the notes of every big step between old and new. Look for "breaking", "removed" and "minimum version".
5. **Do the parts fit together?** The newest of each part is not always a set that works: language and library, build tool and plugin, driver and CUDA and AI library, system and driver. Take the newest set that fits, and name the part that holds it back.
6. **No web access?** Say so. Mark the version "from memory, not checked" and give the command that checks it.

## 3. Raise versions in a project

1. Save the work, for example with a commit. Run the tests once before: what fails already?
2. List what is old. First come known security holes, then what gets no more repairs, then the rest.
3. Take small steps. Repairs and small versions can go together. Each big version goes alone. Mostly the language and the build tool come first, then the framework, then the libraries on top of it.
4. **One step, then test, then the next one.** Raise it, build, run the tests, start the program and look at it, save. When it fails, read the notes and repair your code. When you cannot repair it now, take back only this step, write down the reason and go on.
5. Never weaken a test, switch off a check or force parts together that do not fit.
6. Keep the lock file with the project. Look at the places that people forget: the build server, container files, scripts, the documentation, the computer where it really runs.
7. At the end list again what is old. Give the reason for each one that stays.

## 4. Drivers, firmware and systems

These can stop a whole machine. Do one thing at a time, on one machine first.

1. **Look.** Which version runs, which one lies on the disk, what waits to be installed, what was changed lately? Does something update by itself at night? Read the notes and the known faults for exactly this model.
2. **Copy and way back.** Make a copy of what matters and open one file from it. Know the steps back before you start. Some firmware cannot go back: say that first. Can somebody reach the machine when it does not start again?
3. **Who uses it now?** Running jobs, services, other people, your own remote connection. Choose the time with them. End jobs properly, and do not let the restart kill them.
4. **Update one thing.** Not the driver, the system and the firmware together, or you will not know which one broke it.
5. **Restart.** Say before that it is needed. Look first at what else will happen in that restart, such as firmware that waits. Keep the power on until it is finished.
6. **Check that it runs.** Installed is not running. Ask the running part for its version, not the list of packages. Then do a small real piece of work with it. Are all services back by themselves? Test them from outside, on the way that a user takes. A second, older copy or a service that was not restarted can still run the old version.

Only then comes the next thing. With several machines of one kind, update one, watch it for a while, then do the others.

## 5. Traps from real work

| What was seen | What it was | What to do |
|---|---|---|
| New programs could not use the graphics card. Programs that ran already had no problem. | A nightly job had replaced the driver on the disk, without a restart. The old one was still loaded. | Compare the loaded version with the one on the disk. Let a driver update and its restart always go together. |
| "This machine needs a restart", but the driver was fine. | New firmware was waiting and would be written during the restart. | Look at the history before you restart, on Linux with `fwupdmgr get-history`. Plan time and safe power for it. |
| "It is 20 percent faster since the update." | The measurement before and after does not compare the same thing: other load, other settings, a cold start. | Same task, same settings, same load, several runs, one change. Else say that it is no comparison. |
| The service looked healthy, but nobody could reach it. | After a move, a forwarding service still sent everything to the old address. | After a move, list everything that points to the old place. Test the whole way from outside. |

## Report

One table: name, before, now, newest stable, its date, source. Then: what stays older and why, what still needs a restart, how you saw that the new version really runs, the way back, and what you did not check.
