# Where to look for each world

This text ends with a section named "End of life". If that is missing, your app cut it off.

Lines with **Look** raise no version of your programs or libraries. Some of them first get the newest lists, and where one does more, the line says so. Lines with **Raise** change something: use them only when an update is wanted. The commands and addresses were compared with the pages of their makers on 2026-12-30. When a command does not work, ask the program with `--help` and look at the page. NAME, OWNER and VERSION stand for your own words.

## Python

- **Look:** `python3 -m pip list --outdated` or `uv pip list --outdated`, in the environment of the project.
- **Look at one:** `python3 -m pip index versions NAME` shows only stable versions. With date: `https://pypi.org/pypi/NAME/json`.
- **Raise:** `python3 -m pip install --upgrade NAME`, with uv `uv lock --upgrade-package NAME`. Use an environment of the project, not the Python of the system.
- **Python itself:** `https://devguide.python.org/versions/`. Take a version with the status "bugfix" that your libraries support.

## Node

- **Look:** `npm outdated`. "Wanted" fits your present range. "Latest" is what the maker marks as current.
- **Look at one:** `npm view NAME dist-tags` and `npm view NAME time`. Known holes: `npm audit`.
- **Raise:** `npm install NAME@latest`.
- **Node itself:** `https://nodejs.org/en/about/previous-releases`. For products in use take only versions marked LTS.

## Rust

- **Look:** `rustup check`, and in the project `cargo update --dry-run --verbose`. One package: `cargo info NAME`.
- **Raise:** `rustup update`, then `cargo update`. A new big version needs a change in `Cargo.toml`.

## Go

- **Look:** `go list -m -u all`. Known holes: `govulncheck ./...`.
- **Raise:** `go get NAME@latest`, then `go mod tidy`.
- **Go itself:** `https://go.dev/dl/?mode=json`. Only the two newest big versions get repairs.

## Java, Kotlin and Android

- **Java:** `https://api.adoptium.net/v3/info/available_releases` names the newest version and the newest long-term one.
- **Look with Maven:** `mvn versions:display-dependency-updates`.
- **Gradle:** `https://services.gradle.org/versions/current`. **Raise:** `./gradlew wrapper --gradle-version latest`.
- **Look with Android:** `sdkmanager --list` shows only stable packages. **Raise:** `sdkmanager --update`.
- **Fit:** the table of Android Gradle Plugin, Gradle and Android Studio is at `https://developer.android.com/build/releases/about-agp`.

## Swift and Xcode

- **Look:** `swift --version`, `xcodebuild -version`, and in the project `swift package update --dry-run`.
- **Raise:** `swift package update`.
- **Newest:** `https://www.swift.org/install/`. Which Xcode needs which macOS: `https://developer.apple.com/xcode/system-requirements/`.

## .NET

- **Look:** `dotnet sdk check`, and in the project `dotnet package list --outdated`. Then once more with `--vulnerable` and once with `--deprecated`: only one of the three at a time. It first restores the project, which loads packages and writes the folder `obj`. `--no-restore` stops that when the project was restored before. Up to .NET 9 it is `dotnet list package`.
- **Support:** `https://dotnet.microsoft.com/en-us/platform/support/policy/dotnet-core`. Even numbers get three years, odd ones two.

## Homebrew

- **Look:** `brew outdated`. With `--greedy` also apps that update themselves. `brew upgrade --dry-run` shows the plan. `brew update` gets the newest lists before that, but it also renews Homebrew itself.
- **Raise:** `brew upgrade NAME`. Keep one version: `brew pin NAME`.

## Debian and Ubuntu

- **Look:** `sudo apt update` gets the newest lists and installs nothing, then `apt list --upgradeable`. One package: `apt-cache policy NAME`. The plan: `apt-get --simulate upgrade`. Held back: `apt-mark showhold`.
- **Raise:** `sudo apt upgrade`. Hold one back: `sudo apt-mark hold NAME`.
- **Restart needed?** When the file `/run/reboot-required` is there. `/run/reboot-required.pkgs` names the packages.
- **By itself at night?** `/etc/apt/apt.conf.d/20auto-upgrades`, and the logs in `/var/log/unattended-upgrades`.
- **Next Ubuntu:** `do-release-upgrade -c` only looks. From one long-term version you go to the next one, without a jump.
- A package here can have an old number and all security repairs. Compare with the security notes of the system, not only with the number of the maker.

## Fedora and Red Hat

- **Look:** `dnf check-upgrade`. It ends with 100 when there are updates. Security: `dnf advisory list --security`, in older versions `dnf updateinfo list --security`.
- **Raise:** `sudo dnf upgrade`. Way back: `sudo dnf history undo last`.
- **Restart needed?** `dnf needs-restarting`, in older versions with `-r`. It ends with 1 when a restart is recommended.

## Windows

- **Look:** `winget upgrade` alone only shows a list. One program: `winget show --id NAME --versions`.
- **Raise:** `winget upgrade --id NAME`. Keep one version: `winget pin add --id NAME`.
- **Windows itself:** Settings, Windows Update. Versions and end of support: `https://learn.microsoft.com/windows/release-health/`. Other Microsoft products: `https://learn.microsoft.com/lifecycle/products/`.
- **Linux inside Windows:** `wsl --version`, **Raise:** `wsl --update`.

## Mac, iPhone and iPad

- **Look:** `sw_vers` and `softwareupdate --list`.
- **Raise:** `softwareupdate --install "NAME FROM THE LIST"`, for a new system with `--restart`. Make a copy of your data first.
- **What each update repairs:** `https://support.apple.com/100100`.

## Containers

- **Look:** `docker buildx imagetools inspect NAME:VERSION` shows the real content behind a name. All versions: `skopeo list-tags docker://docker.io/library/NAME`.
- Write a real version into the container file, and its digest when the same bytes matter. Do not write `latest`.
- **Raise:** get the new image **and** make the container new. A running container keeps the old image.
- Look also at the system inside the image: it has its own end of support.

## AI libraries and CUDA

- **Go from below to above:** card, driver, the highest CUDA version of that driver, then the build of the library.
- **Look:** `nvidia-smi`. "KMD Version" is the driver and "CUDA UMD Version" the highest CUDA version that it can do. Older drivers call them "Driver Version" and "CUDA Version". The installed toolkit is another number: `nvcc --version`.
- **Does it really use the card?** `python3 -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"`. Then calculate something small on the card.
- **Fit:** `https://docs.nvidia.com/deploy/cuda-compatibility/`. PyTorch: take "Stable", not "Preview", at `https://pytorch.org/get-started/locally/`.
- A server program for models often needs one exact version of its AI library. Raise the two together.

## NVIDIA drivers

- **Loaded now:** `cat /proc/driver/nvidia/version`. **On the disk:** `modinfo --field version nvidia`. Two different numbers, or the message "Driver/library version mismatch", mean: a restart is missing.
- **Look on Ubuntu:** `sudo ubuntu-drivers list`, for servers and computing with `--gpgpu`.
- **Newest:** `https://www.nvidia.com/en-us/drivers/`, for data centers `https://docs.nvidia.com/datacenter/tesla/drivers/releases.json`. Take a production or long-term branch. A new feature branch has short support, and a beta is for trying out.
- **Secure Boot** loads only signed drivers. The packages of the system are signed, a driver that you build yourself is not.

## Firmware on Linux

- **Look:** `fwupdmgr get-devices`, `fwupdmgr refresh`, `fwupdmgr get-updates`.
- **What was done, and what waits:** `fwupdmgr get-history`.
- **Raise:** `fwupdmgr update`. It can write during the next restart. Do not cut the power.
- **Way back:** `fwupdmgr get-releases` shows what can be installed. Not every device can go back.
- A Mac gets its firmware with macOS. For Windows look at the page of the maker of the device.

## GitHub releases

- **Look:** `gh release view --repo OWNER/NAME --json tagName,publishedAt,isPrerelease,url`, or `https://api.github.com/repos/OWNER/NAME/releases/latest`.
- **All finished ones:** `gh release list --repo OWNER/NAME --exclude-pre-releases --exclude-drafts`.
- "Latest" is a mark that the maker sets. It can be a repair of an older line. Some projects have only tags and no releases. An archived project gets no more repairs.

## End of life

- `https://endoflife.date/` shows the dates of many products, for programs `https://endoflife.date/api/v1/products/NAME`. Volunteers write it, so check a date that matters with the maker.
