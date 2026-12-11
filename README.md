# Frogbot for WinGet

Community package proposal for **JFrog.Frogbot**, initially targeting Frogbot **3.8.3**, Windows x64. This project is not affiliated with JFrog or Microsoft.

WinGet needs a manifest pointing to JFrog's existing executable, not a new installer or a copy of the binary. The manifests are under `manifests/j/JFrog/Frogbot/3.8.3/` and use the portable installer type to expose the `frogbot` command.

## Current status

- Retrieved the latest stable GitHub release: v3.8.3.
- Checked the community repository's JFrog folder: it contains Cli and Conan, with no Frogbot entry at the time of preparation.
- Downloaded the version-specific executable from JFrog and confirmed it is a Windows x64 console executable.
- Calculated its SHA-256 and matched it against JFrog's `.sha256` file: `72937362E34099E65D6F1F502FBDBEF21370F73FFFBB4163B73A5638EBF13F61`.
- Windows installation testing and submission are still required. Creating these files does not publish the package.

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
winget list --id JFrog.Frogbot --exact
```

Confirm the version is 3.8.3 and the command resolves to WinGet's installed copy. If another Frogbot installation already exists on PATH, resolve that conflict before judging this test. Installing the executable does not configure scanning; real scans need the credentials and configuration described in JFrog's documentation.

Test removal as well:

```powershell
winget uninstall --id JFrog.Frogbot --exact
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
