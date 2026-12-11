# Frogbot for WinGet

Community package proposal for **JFrog.Frogbot**, initially targeting Frogbot **3.8.3**, Windows x64. This project is not affiliated with JFrog or Microsoft.

WinGet needs a manifest pointing to JFrog's existing executable, not a new installer or a copy of the binary. The manifests are under `manifests/j/JFrog/Frogbot/3.8.3/` and use the portable installer type to expose the `frogbot` command.

## Current status

- Retrieved the latest stable GitHub release: v3.8.3.
- Checked the community repository's JFrog folder: it contains Cli and Conan, with no Frogbot entry at the time of preparation.
- Downloaded the version-specific executable from JFrog and confirmed it is a Windows x64 console executable.
- Calculated its SHA-256 and matched it against JFrog's `.sha256` file: `72937362E34099E65D6F1F502FBDBEF21370F73FFFBB4163B73A5638EBF13F61`.
- Windows validation, installation, version/help commands, package listing, and uninstallation [passed on GitHub Actions](https://github.com/ozbillwang/frogbot/actions/runs/48706243718).
- Submitted to Microsoft: [winget-pkgs PR #503211](https://github.com/microsoft/winget-pkgs/pull/503211). Publication is pending Microsoft review and contributor agreement clearance.
- Manifests use the currently recommended 1.28.0 schema; use a current WinGet client for local validation.

## 1. Get the files onto Windows

Copy this project to a Windows computer with WinGet available. Open PowerShell in the copied project folder. Check:

```powershell
winget --version
winget search frogbot --source winget
```

If someone has already submitted it, inspect their package before creating a duplicate submission. Also search the repository's open pull requests for Frogbot.

## 2. Validate and install locally

```powershell
$manifest = '.\manifests\j\JFrog\Frogbot\3.8.3'
winget validate --manifest $manifest
```

Enable local manifests from an **administrator PowerShell** window:

```powershell
winget settings --enable LocalManifestFiles
```

Then return to your normal PowerShell window in the project folder:

```powershell
winget install --manifest $manifest --scope user
```

Open a new PowerShell window so PATH changes are available, then check:

```powershell
Get-Command frogbot
frogbot --version
frogbot --help
winget list --name Frogbot --exact
```

Confirm the version is 3.8.3 and the command resolves to WinGet's installed copy. If another Frogbot installation already exists on PATH, resolve that conflict before judging this test. Installing the executable does not configure scanning; real scans need the credentials and configuration described in JFrog's documentation.

Before public catalog publication, find the local portable installation by name; its catalog identifier may not correlate yet. Test removal as well:

```powershell
winget uninstall --name Frogbot --exact
```

Record the WinGet version, Windows version, and validation/install/help/version/uninstall results for the submission. Do not submit until these checks pass.

## 3. Submit to the community repository

1. Sign into GitHub and fork https://github.com/microsoft/winget-pkgs.
2. Clone your fork on Windows. Because the repository is large, a sparse checkout is useful (requires Git):

   ```powershell
   git clone --filter=blob:none --sparse https://github.com/YOUR-GITHUB-USERNAME/winget-pkgs.git
   Set-Location winget-pkgs
   git sparse-checkout set manifests/j/JFrog
   git switch -c add-jfrog-frogbot-3.8.3
   ```

3. Copy this project's `manifests/j/JFrog/Frogbot` directory into the same location in your fork. Copy only that directory, not this README or the verification script.
4. Re-run `winget validate --manifest .\manifests\j\JFrog\Frogbot\3.8.3` inside the fork.
5. Commit and push:

   ```powershell
   git add manifests/j/JFrog/Frogbot/3.8.3
   git commit -m "New package: JFrog.Frogbot version 3.8.3"
   git push -u origin add-jfrog-frogbot-3.8.3
   ```

6. On GitHub, open a pull request from your branch to `microsoft/winget-pkgs` (`master`). Follow the current contribution instructions and PR template. Include your Windows test results and address automated checks or reviewer feedback.

Microsoft must accept and merge the submission, and its source must update, before the package becomes publicly searchable. Approval is not guaranteed.

## 4. Use the published package

After it is accepted and available in the WinGet source:

```powershell
winget source update
winget search frogbot --source winget
winget install --id JFrog.Frogbot --exact --source winget
frogbot --version
```

For future published versions:

```powershell
winget upgrade --id JFrog.Frogbot --exact --source winget
```

## Maintaining the package

Each new release needs its own version directory, version-specific download URL, and freshly verified SHA-256. Update all three manifests, including release and license links. Do not use a `latest` URL: WinGet must be able to download the same bytes for a given version. Add additional architectures only after verifying JFrog actually publishes those Windows builds.

The optional Python 3 helper checks the current manifest's download without executing it:

```powershell
python .\scripts\verify-download.py
```

It uses only Python's standard library. It does not replace validation or installation testing on Windows.

## References

- [Frogbot releases](https://github.com/jfrog/frogbot/releases)
- [Frogbot documentation](https://jfrog.com/help/r/jfrog-security-user-guide/shift-left-on-security/frogbot)
- [Create a WinGet manifest](https://learn.microsoft.com/windows/package-manager/package/manifest)
- [Submit a manifest](https://learn.microsoft.com/windows/package-manager/package/repository)
- [Community repository contribution guide](https://github.com/microsoft/winget-pkgs/blob/master/CONTRIBUTING.md)

## Automated release monitoring

The workflow `.github/workflows/update-frogbot.yml` checks the latest stable Frogbot release every six hours, at minute 23 (UTC). You can also run it from GitHub's **Actions → Update Frogbot package → Run workflow**.

On each run it:

1. Reads JFrog's latest stable GitHub release, ignoring prereleases.
2. Downloads the corresponding Windows x64 executable, checks its PE architecture and SHA-256 against JFrog's checksum, and generates a new three-file version folder when needed.
3. Runs `winget validate` on a Windows runner.
4. Commits new manifests to this repository's default branch.
5. Creates a GitHub release with a ZIP containing the manifests, unless that release already exists.
6. Optionally submits a pull request to `microsoft/winget-pkgs`, skipping versions already published or with an open submission.

A GitHub release in **your repository** is a downloadable manifest bundle. Public WinGet availability still requires Microsoft's acceptance. The workflow does not execute Frogbot or perform installation/uninstallation tests. Test the initial package on Windows before enabling automatic upstream submissions. The checker tracks the latest stable release only; it does not backfill releases skipped between runs. It uses the verified 3.8.3 manifests as a metadata template, so changes to JFrog's download layout or package metadata may require maintenance.

### Enable automatic generation and GitHub releases

1. Create a GitHub repository for this project (separate from your `winget-pkgs` fork) and push these files to its default branch.
2. Enable GitHub Actions in **Settings → Actions → General**. The workflow requests `contents: write` to commit manifests and create releases. Repository or organization policies must allow it to push to the default branch; branch rules requiring pull requests will block this direct-commit workflow.
3. Run the workflow manually once and inspect its logs and generated release. It can publish the existing 3.8.3 manifest bundle on the first run.
4. Leave it enabled for scheduled checks. Scheduled runs use the workflow on the default branch and may be delayed. GitHub can disable schedules in public repositories after 60 days without repository activity; check Actions if monitoring stops.

No personal token is required for generation or releases in your own repository: these use the built-in `GITHUB_TOKEN`.

### Enable automatic WinGet submissions

After the initial package has passed Windows testing and preferably been accepted by Microsoft:

1. Fork `microsoft/winget-pkgs` to the GitHub account that will make submissions.
2. Create a GitHub personal access token following [WingetCreate's token instructions](https://github.com/microsoft/winget-create/blob/main/doc/token.md). The token must be able to write to that fork and open upstream pull requests; this workflow's own `GITHUB_TOKEN` cannot provide that cross-repository access.
3. In this project's **Settings → Secrets and variables → Actions → Secrets**, create `WINGET_TOKEN` with that token.
4. In the **Variables** tab, create `SUBMIT_TO_WINGET` with the value `true`.
5. Run the workflow manually and check the submission result. Complete any one-time contributor agreement or reviewer requests on GitHub.

The token is passed to WingetCreate through its supported `WINGET_CREATE_GITHUB_TOKEN` environment variable. To stop upstream submissions, remove the variable or set it to `false`; monitoring and manifest releases continue. Failed downloads, checksum mismatches, validation failures, push failures, and submission failures fail the workflow for inspection. A later run retries an unfinished release or submission rather than requiring another upstream version.

### Run the updater locally

Requires Python 3.9 or newer:

```sh
python3 scripts/update-manifests.py
```

This downloads and verifies the latest Windows binary and writes manifests locally. It does not commit, release, or submit anything outside GitHub Actions.

## License

This repository's packaging scripts, workflows, manifests, and documentation are licensed under the [MIT License](LICENSE), copyright (c) 2026 Bill Wang.

JFrog Frogbot itself is separately licensed under [Apache-2.0](https://github.com/jfrog/frogbot/blob/v3.8.3/LICENSE). The license fields in the WinGet manifests describe the Frogbot application.
